"""Example tool ranking using ASCII-folded Turkish text, BM25 and optional RRF."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import math
import re
from typing import Iterable


_TURKISH_LOWER_MAP = str.maketrans({"İ": "i", "I": "ı", "Ş": "ş", "Ğ": "ğ", "Ü": "ü", "Ö": "ö", "Ç": "ç"})
_ASCII_FOLD_MAP = str.maketrans({"ı": "i", "ş": "s", "ğ": "g", "ü": "u", "ö": "o", "ç": "c"})
_TOKEN_RE = re.compile(r"[a-z0-9çğıöşü]+")


def turkish_normalize(text: str, *, ascii_fold: bool = True) -> str:
    lowered = text.translate(_TURKISH_LOWER_MAP).lower()
    return lowered.translate(_ASCII_FOLD_MAP) if ascii_fold else lowered


def tokenize_with_ngrams(text: str) -> list[str]:
    """Emit word tokens, five-character prefixes (len>=5), and 3/4-char subword n-grams."""
    norm = turkish_normalize(text, ascii_fold=True)
    words = _TOKEN_RE.findall(norm)
    features: list[str] = []
    for w in words:
        features.append(f"w:{w}")
        if len(w) >= 5:
            features.append(f"p:{w[:5]}")
        if len(w) >= 3:
            for n in (3, 4):
                if len(w) >= n:
                    for i in range(len(w) - n + 1):
                        features.append(f"g{n}:{w[i : i + n]}")
    return features


@dataclass(frozen=True)
class ToolDescriptor:
    name: str
    description: str
    parameters_text: str
    allowed_roles: frozenset[str]
    family: str = "general"


class RBACHybridToolRanker:
    """Fail-closed RBAC pre-filtered BM25 + optional external dense rank RRF fusion."""

    def __init__(self, tools: Iterable[ToolDescriptor], k1: float = 1.5, b: float = 0.75) -> None:
        self._tools: list[ToolDescriptor] = list(tools)
        if len({tool.name for tool in self._tools}) != len(self._tools):
            raise ValueError("Tool names must be unique")
        self._k1 = k1
        self._b = b
        self._doc_tfs: dict[str, Counter[str]] = {}
        self._doc_lens: dict[str, int] = {}
        self._df: Counter[str] = Counter()

        for tool in self._tools:
            text = f"{tool.name} {tool.description} {tool.parameters_text}"
            feats = tokenize_with_ngrams(text)
            tf = Counter(feats)
            self._doc_tfs[tool.name] = tf
            self._doc_lens[tool.name] = len(feats)
            for term in tf:
                self._df[term] += 1

        self._avgdl = (
            sum(self._doc_lens.values()) / len(self._tools) if self._tools else 1.0
        )

    def _bm25_score(self, query_terms: list[str], tool_name: str, corpus_n: int) -> float:
        tf = self._doc_tfs[tool_name]
        dl = self._doc_lens[tool_name]
        score = 0.0
        for term in query_terms:
            freq = tf.get(term, 0)
            if freq == 0:
                continue
            df = self._df.get(term, 0)
            idf = math.log(1.0 + (corpus_n - df + 0.5) / (df + 0.5))
            denom = freq + self._k1 * (1.0 - self._b + self._b * (dl / self._avgdl))
            score += idf * (freq * (self._k1 + 1.0)) / denom
        return score

    def rank(
        self,
        query: str,
        *,
        caller_role: str,
        top_k: int = 5,
        dense_ranking: list[str] | None = None,
        rrf_k: int = 60,
    ) -> list[tuple[ToolDescriptor, float]]:
        """Rank strictly within caller_role's authorized tools (fail-closed)."""
        authorized = [t for t in self._tools if caller_role in t.allowed_roles]
        if not authorized or top_k <= 0:
            return []

        q_terms = tokenize_with_ngrams(query)
        if not q_terms:
            return []
        corpus_n = len(self._tools)

        bm25_scored = [
            (t, self._bm25_score(q_terms, t.name, corpus_n)) for t in authorized
        ]
        bm25_scored = [pair for pair in bm25_scored if pair[1] > 0]
        bm25_scored.sort(key=lambda pair: (-pair[1], pair[0].name))

        if not dense_ranking:
            return bm25_scored[:top_k]

        auth_names = {t.name for t in authorized}
        bm25_rank = {t.name: idx + 1 for idx, (t, _) in enumerate(bm25_scored)}
        filtered_dense = [name for name in dense_ranking if name in auth_names]
        dense_rank = {name: idx + 1 for idx, name in enumerate(filtered_dense)}

        fused: list[tuple[ToolDescriptor, float]] = []
        for t in authorized:
            if t.name not in bm25_rank and t.name not in dense_rank:
                continue
            score = 1.0 / (rrf_k + bm25_rank[t.name]) if t.name in bm25_rank else 0.0
            if t.name in dense_rank:
                score += 1.0 / (rrf_k + dense_rank[t.name])
            fused.append((t, score))

        fused.sort(key=lambda pair: (-pair[1], pair[0].name))
        return fused[:top_k]
