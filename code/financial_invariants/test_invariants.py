"""Unit tests for the illustrative claim checks."""
from __future__ import annotations

from decimal import Decimal
import unittest

from code.financial_invariants.verifier_invariants import (
    AuthorizedRecord,
    CoverageWindow,
    ExecutionReceipt,
    FinancialClaim,
    parse_strict_decimal,
    verify_financial_publication,
)


class TestFinancialInvariants(unittest.TestCase):
    def setUp(self) -> None:
        self.authorized_stores = {"S01"}
        self.records = {
            "BANK-1": AuthorizedRecord(
                record_id="BANK-1",
                domain="external_settlement",
                store_id="S01",
                authority="bank_statement",
                amount=Decimal("3250.00"),
                currency="TRY",
            ),
            "CARGO-1": AuthorizedRecord(
                record_id="CARGO-1",
                domain="external_settlement",
                store_id="S01",
                authority="manual_cargo",
                amount=Decimal("3250.00"),
                currency="TRY",
            ),
            "OTHER-STORE": AuthorizedRecord(
                record_id="OTHER-STORE",
                domain="commercial",
                store_id="S02",
                authority="erp_ledger",
                amount=Decimal("1000.00"),
                currency="TRY",
            ),
            "KNOW-POS": AuthorizedRecord(
                record_id="KNOW-POS",
                domain="commercial",
                store_id="S01",
                authority="knowledge_card",
                amount=Decimal("2.50"),
                currency="PCT",
            ),
        }
        self.receipts = {
            "RCPT-1": ExecutionReceipt(
                receipt_id="RCPT-1",
                domain="external_settlement",
                amount=Decimal("3250.00"),
                currency="TRY",
            )
        }
        self.coverages = [
            CoverageWindow(
                source="bank_statement",
                store_id="S01",
                start_date="2026-01-15",
                end_date="2026-01-15",
                fully_covered=True,
            )
        ]

    def test_rejects_binary_float(self) -> None:
        with self.assertRaises(ValueError):
            parse_strict_decimal(3250.10)
        self.assertEqual(parse_strict_decimal("3250.10"), Decimal("3250.10"))

    def test_valid_proven_claim_passes(self) -> None:
        claim = FinancialClaim(
            claim_id="C1",
            claim_type="missing_record",
            certainty="proven",
            store_id="S01",
            amount="3250.00",
            currency="TRY",
            evidence_ids=("BANK-1",),
            receipt_ids=("RCPT-1",),
            required_coverage=(("bank_statement", "S01", "2026-01-15", "2026-01-15"),),
        )
        res = verify_financial_publication(
            authorized_stores=self.authorized_stores,
            records=self.records,
            receipts=self.receipts,
            coverages=self.coverages,
            claims=[claim],
            visible_text="Bank statement entry BANK-1 (3,250.00 TRY) has no matching ledger entry on 2026-01-15.",
        )
        self.assertEqual(res.decision, "ALLOW")

    def test_blocks_out_of_scope_store_leak(self) -> None:
        claim = FinancialClaim(
            claim_id="C-LEAK",
            claim_type="discrepancy",
            certainty="proven",
            store_id="S01",
            amount="1000.00",
            currency="TRY",
            evidence_ids=("OTHER-STORE",),
            receipt_ids=(),
        )
        res = verify_financial_publication(
            authorized_stores=self.authorized_stores,
            records=self.records,
            receipts=self.receipts,
            coverages=self.coverages,
            claims=[claim],
        )
        self.assertEqual(res.decision, "BLOCK")
        self.assertTrue(any("INV1_UNAUTHORIZED_RECORD" in v for v in res.violations))

    def test_blocks_double_counting_single_record(self) -> None:
        c1 = FinancialClaim(
            claim_id="C-A",
            claim_type="explanation",
            certainty="proven",
            store_id="S01",
            amount="3250.00",
            currency="TRY",
            evidence_ids=("BANK-1",),
            receipt_ids=("RCPT-1",),
        )
        c2 = FinancialClaim(
            claim_id="C-B",
            claim_type="explanation",
            certainty="proven",
            store_id="S01",
            amount="3250.00",
            currency="TRY",
            evidence_ids=("BANK-1",),
            receipt_ids=("RCPT-1",),
        )
        res = verify_financial_publication(
            authorized_stores=self.authorized_stores,
            records=self.records,
            receipts=self.receipts,
            coverages=self.coverages,
            claims=[c1, c2],
        )
        self.assertEqual(res.decision, "BLOCK")
        self.assertTrue(any("INV4_DOUBLE_COUNTING" in v for v in res.violations))

    def test_downgrades_when_claimed_deposit_date_outside_coverage(self) -> None:
        # Reproduces the cash-deposit date-coverage lesson:
        # Statement covers 2026-01-15, NOT 2026-01-14 -> downgrade certainty instead of declaring proven deficit.
        claim = FinancialClaim(
            claim_id="C-DATE",
            claim_type="missing_record",
            certainty="proven",
            store_id="S01",
            amount="3250.00",
            currency="TRY",
            evidence_ids=("BANK-1",),
            receipt_ids=("RCPT-1",),
            required_coverage=(("bank_statement", "S01", "2026-01-14", "2026-01-15"),),
        )
        res = verify_financial_publication(
            authorized_stores=self.authorized_stores,
            records=self.records,
            receipts=self.receipts,
            coverages=self.coverages,
            claims=[claim],
        )
        self.assertEqual(res.decision, "DOWNGRADE_TO_POSSIBLE")
        self.assertTrue(any("INV5_INCOMPLETE_COVERAGE" in v for v in res.violations))

    def test_blocks_v6_knowledge_card_as_rate_proof(self) -> None:
        # Reproduces V6 (P=1): a knowledge card cannot serve as transactional amount/rate proof.
        claim = FinancialClaim(
            claim_id="C-V6",
            claim_type="explanation",
            certainty="proven",
            store_id="S01",
            amount="2.50",
            currency="PCT",
            evidence_ids=("KNOW-POS",),
            receipt_ids=(),
        )
        res = verify_financial_publication(
            authorized_stores=self.authorized_stores,
            records=self.records,
            receipts=self.receipts,
            coverages=self.coverages,
            claims=[claim],
        )
        self.assertEqual(res.decision, "BLOCK")
        self.assertTrue(any("INV2_UNGROUNDED_AMOUNT" in v for v in res.violations))

    def test_downgrades_manual_cargo_alone_from_proven(self) -> None:
        claim = FinancialClaim(
            claim_id="C-CARGO",
            claim_type="explanation",
            certainty="proven",
            store_id="S01",
            amount="3250.00",
            currency="TRY",
            evidence_ids=("CARGO-1",),
            receipt_ids=("RCPT-1",),
        )
        res = verify_financial_publication(
            authorized_stores=self.authorized_stores,
            records=self.records,
            receipts=self.receipts,
            coverages=self.coverages,
            claims=[claim],
        )
        self.assertEqual(res.decision, "DOWNGRADE_TO_POSSIBLE")
        self.assertTrue(any("INV6_UNCORROBORATED_SOURCE" in v for v in res.violations))

    def test_blocks_personal_accusation_language(self) -> None:
        res = verify_financial_publication(
            authorized_stores=self.authorized_stores,
            records=self.records,
            receipts=self.receipts,
            coverages=self.coverages,
            claims=[],
            visible_text="Synthetic negative test: staff member misappropriated the missing funds.",
        )
        self.assertEqual(res.decision, "BLOCK")
        self.assertTrue(any("INV3_ACCUSATION" in v for v in res.violations))


if __name__ == "__main__":
    unittest.main()
