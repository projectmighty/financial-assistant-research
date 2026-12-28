"""Illustrative checks on structured claims supplied by a trusted caller.

Assumes pre-scoped records and externally verified receipts and coverage.
Does not certify prose, infer causation, authorize transactions, or reconcile
multi-record transfers. A downgrade is a signal for the caller to handle.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
import re
from typing import Any


ACCUSATION_PATTERNS = (
    re.compile(r"\b(çaldı|zimmet|zimmetine|hırsız|suçlu|kasıtlı olarak sakladı)\b", re.IGNORECASE),
    re.compile(r"\b(stole|embezzled|misappropriated|theft|guilty of fraud)\b", re.IGNORECASE),
)

UNCORROBORATED_AUTHORITIES = frozenset({"manual_cargo", "staff_claim", "knowledge_card"})


def parse_strict_decimal(value: Any, field_name: str = "amount") -> Decimal:
    """Parse an exact Decimal while explicitly rejecting binary float inputs."""
    if isinstance(value, bool) or isinstance(value, float):
        raise ValueError(
            f"Field '{field_name}' rejected binary float/bool ({type(value).__name__}); "
            "pass exact Decimal or decimal string."
        )
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError(f"Field '{field_name}' must be a finite Decimal.")
        return value
    if isinstance(value, (int, str)):
        try:
            dec = Decimal(str(value).strip())
        except InvalidOperation as exc:
            raise ValueError(f"Field '{field_name}' is not a valid decimal: {value!r}") from exc
        if not dec.is_finite():
            raise ValueError(f"Field '{field_name}' must be a finite Decimal.")
        return dec
    raise ValueError(f"Unsupported numeric type for '{field_name}': {type(value).__name__}")


@dataclass(frozen=True)
class AuthorizedRecord:
    record_id: str
    domain: str  # "commercial" | "statutory_official" | "external_settlement"
    store_id: str
    authority: str  # e.g. "erp_ledger", "bank_statement", "manual_cargo", "knowledge_card"
    amount: Decimal
    currency: str


@dataclass(frozen=True)
class CoverageWindow:
    source: str
    store_id: str
    start_date: str
    end_date: str
    fully_covered: bool


@dataclass(frozen=True)
class ExecutionReceipt:
    receipt_id: str
    domain: str
    amount: Decimal
    currency: str
    read_only: bool = True


@dataclass(frozen=True)
class FinancialClaim:
    claim_id: str
    claim_type: str  # "discrepancy" | "missing_record" | "no_discrepancy" | "explanation"
    certainty: str  # "proven" | "possible"
    store_id: str
    amount: Any  # validated strictly via parse_strict_decimal
    currency: str
    evidence_ids: tuple[str, ...]
    receipt_ids: tuple[str, ...]
    required_coverage: tuple[tuple[str, str, str, str], ...] = ()  # (source, store, start, end)
    summary_text: str = ""
    has_contradictory_evidence: bool = False
    is_write_action: bool = False


@dataclass
class VerificationDecision:
    decision: str  # "ALLOW" | "DOWNGRADE_TO_POSSIBLE" | "BLOCK"
    violations: list[str] = field(default_factory=list)
    downgraded_claims: list[str] = field(default_factory=list)


def verify_financial_publication(
    *,
    authorized_stores: set[str],
    records: dict[str, AuthorizedRecord],
    receipts: dict[str, ExecutionReceipt],
    coverages: list[CoverageWindow],
    claims: list[FinancialClaim],
    visible_text: str = "",
) -> VerificationDecision:
    """Report selected inconsistencies, with partial checks on visible text."""
    hard_violations: list[str] = []
    soft_downgrades: list[str] = []

    # Invariant 3 (partial): Non-accusation check on visible prose
    for pat in ACCUSATION_PATTERNS:
        if pat.search(visible_text):
            hard_violations.append("INV3_ACCUSATION: Visible response contains personal accusation language.")
            break

    # Track record amount consumption to enforce Invariant 4 (no double-counting)
    consumed_by_record: dict[str, Decimal] = {}

    for claim in claims:
        # Invariant 3: Read-only boundary
        if claim.is_write_action:
            hard_violations.append(f"INV3_WRITE_FORBIDDEN: Claim {claim.claim_id} attempted mutating write.")

        # Strict Decimal contract (Invariant 2 prerequisite)
        try:
            claim_amount = parse_strict_decimal(claim.amount, f"{claim.claim_id}.amount")
        except ValueError as exc:
            hard_violations.append(f"INV2_FLOAT_OR_INVALID_NUMBER: {exc}")
            continue

        # Invariant 1: Scope & authority proof + domain separation
        if claim.store_id not in authorized_stores:
            hard_violations.append(
                f"INV1_OUT_OF_SCOPE_STORE: Claim {claim.claim_id} references unauthorized store '{claim.store_id}'."
            )

        cited_records: list[AuthorizedRecord] = []
        domains_used: set[str] = set()
        for rid in claim.evidence_ids:
            rec = records.get(rid)
            if rec is None:
                hard_violations.append(f"INV1_UNKNOWN_RECORD: Claim {claim.claim_id} cites missing record '{rid}'.")
                continue
            if rec.store_id not in authorized_stores:
                hard_violations.append(
                    f"INV1_UNAUTHORIZED_RECORD: Claim {claim.claim_id} cites record '{rid}' outside grant."
                )
                continue
            cited_records.append(rec)
            if rec.domain in {"commercial", "statutory_official"}:
                domains_used.add(rec.domain)

        if {"commercial", "statutory_official"}.issubset(domains_used):
            hard_violations.append(
                f"INV1_DOMAIN_CONFLATION: Claim {claim.claim_id} mixes commercial and statutory_official records."
            )

        # Invariant 2: Engine-backed or authoritative-row-backed financial numbers
        backed = False
        for rcpt_id in claim.receipt_ids:
            rcpt = receipts.get(rcpt_id)
            if rcpt is not None and rcpt.currency == claim.currency and rcpt.amount == claim_amount:
                backed = True
                break
        if not backed:
            for rec in cited_records:
                if (
                    rec.authority not in UNCORROBORATED_AUTHORITIES
                    and rec.currency == claim.currency
                    and rec.amount == claim_amount
                ):
                    backed = True
                    break
        if claim_amount != Decimal("0") and not backed:
            hard_violations.append(
                f"INV2_UNGROUNDED_AMOUNT: Claim {claim.claim_id} amount {claim_amount} {claim.currency} "
                "lacks matching Decimal receipt or authoritative row."
            )

        # Invariant 4: Conservation & no double-counting across proven claims
        if claim.certainty == "proven" and claim_amount > Decimal("0") and len(cited_records) == 1:
            rec = cited_records[0]
            if rec.currency == claim.currency:
                new_total = consumed_by_record.get(rec.record_id, Decimal("0")) + claim_amount
                consumed_by_record[rec.record_id] = new_total
                if new_total > rec.amount:
                    hard_violations.append(
                        f"INV4_DOUBLE_COUNTING: Record '{rec.record_id}' ({rec.amount} {rec.currency}) "
                        f"over-allocated across proven claims ({new_total} {claim.currency})."
                    )

        # Invariant 5: Explicit full coverage before asserting absence or zero discrepancy
        if claim.claim_type in {"missing_record", "no_discrepancy"} and claim.certainty == "proven":
            if not claim.required_coverage:
                soft_downgrades.append(
                    f"INV5_MISSING_COVERAGE_META: Claim {claim.claim_id} asserts '{claim.claim_type}' "
                    "without declaring verified coverage windows."
                )
            else:
                for src, st, start_d, end_d in claim.required_coverage:
                    matched = any(
                        c.source == src
                        and c.store_id == st
                        and c.start_date <= start_d
                        and c.end_date >= end_d
                        and c.fully_covered
                        for c in coverages
                    )
                    if not matched:
                        soft_downgrades.append(
                            f"INV5_INCOMPLETE_COVERAGE: Claim {claim.claim_id} lacks complete coverage for "
                            f"{src}/{st} [{start_d}..{end_d}]."
                        )

        # Invariant 6: Causal binding & non-closure from manual cargo / staff claim / knowledge card / contradiction
        if claim.certainty == "proven":
            if claim.has_contradictory_evidence:
                soft_downgrades.append(
                    f"INV6_CONTRADICTORY_EVIDENCE: Claim {claim.claim_id} marked 'proven' despite contradiction."
                )
            if cited_records and all(r.authority in UNCORROBORATED_AUTHORITIES for r in cited_records):
                soft_downgrades.append(
                    f"INV6_UNCORROBORATED_SOURCE: Claim {claim.claim_id} relies solely on "
                    f"{sorted({r.authority for r in cited_records})}; cannot be marked 'proven'."
                )

    if hard_violations:
        return VerificationDecision(
            decision="BLOCK",
            violations=hard_violations + soft_downgrades,
            downgraded_claims=soft_downgrades,
        )
    if soft_downgrades:
        return VerificationDecision(
            decision="DOWNGRADE_TO_POSSIBLE",
            violations=soft_downgrades,
            downgraded_claims=soft_downgrades,
        )
    return VerificationDecision(decision="ALLOW")
