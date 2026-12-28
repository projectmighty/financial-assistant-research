"""Example MCP adapter for a pre-indexed, read-only document collection.

The embedding gateway, index builder, identity projection and backend permissions
are external. The offline tests exercise the adapter against in-memory responses.
"""
from __future__ import annotations

import asyncio
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
import math
import os
from typing import Any, Protocol

if __package__:
    from code.turkish_bm25.hybrid_tool_ranker import tokenize_with_ngrams
else:
    # A direct script invocation only places this file's directory on sys.path.
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from turkish_bm25.hybrid_tool_ranker import tokenize_with_ngrams


SERVER_INSTRUCTIONS = """Reference document search.

Usage guidelines:
1. Verify domain rules, VAT/invoice policies, purity/unit conversions, and operational procedures
   using search_knowledge and read_knowledge_document rather than guessing.
2. Always cite domain, source_path and section_path for facts drawn from documents.
3. Epistemic boundary: Reference documents and policy ceilings NEVER prove live transactional
   amounts, applied POS rates, or current store cash/stock balances. Refuse honestly if live
   transactional data is requested without a connected ledger tool.
"""


class AsyncHTTPResponse(Protocol):
    status_code: int

    def json(self) -> Any: ...


class AsyncHTTPClient(Protocol):
    async def post(
        self,
        url: str,
        *,
        headers: dict[str, str],
        json: dict[str, Any],
        timeout: float,
    ) -> AsyncHTTPResponse: ...


class TurkishSparseEncoder:
    """Deterministic Turkish sparse encoder producing Qdrant-compatible sparse vectors.

    Supports either an explicit corpus vocabulary + IDF table or deterministic SHA-256
    feature hashing (for self-contained deployments without external tokenizer artifacts).
    """

    def __init__(
        self,
        *,
        idf_map: dict[str, float] | None = None,
        vocab_map: dict[str, int] | None = None,
        hash_space: int = 262_144,
        k1: float = 1.5,
    ) -> None:
        self._idf_map = idf_map or {}
        self._vocab_map = vocab_map or {}
        self._hash_space = hash_space
        self._k1 = k1

    def _feature_id(self, term: str) -> int:
        if term in self._vocab_map:
            return self._vocab_map[term]
        digest = hashlib.sha256(term.encode("utf-8")).digest()
        return int.from_bytes(digest[:4], "big") % self._hash_space

    def encode_query(self, query: str) -> dict[str, list[Any]]:
        features = tokenize_with_ngrams(query)
        if not features:
            return {"indices": [], "values": []}
        counts = Counter(features)
        weighted: dict[int, float] = {}
        for term, tf in counts.items():
            idx = self._feature_id(term)
            idf = self._idf_map.get(term, 1.5 if term.startswith("w:") else 0.75)
            bm25_tf = (tf * (self._k1 + 1.0)) / (tf + self._k1)
            weighted[idx] = weighted.get(idx, 0.0) + round(idf * bm25_tf, 6)

        ordered = sorted(weighted.items())
        norm = math.sqrt(sum(v * v for _, v in ordered)) or 1.0
        return {
            "indices": [idx for idx, _ in ordered],
            "values": [round(val / norm, 6) for _, val in ordered],
        }


@dataclass(frozen=True)
class BridgeConfig:
    qdrant_url: str
    gateway_url: str
    gateway_api_key: str
    qdrant_readonly_jwt: str
    dense_model_a: str
    dense_model_b: str
    rerank_model: str
    domain_collections: dict[str, str]

    @classmethod
    def from_env(cls) -> "BridgeConfig":
        domains = json.loads(os.environ["RAG_DOMAIN_COLLECTIONS_JSON"])
        if not isinstance(domains, dict) or not domains or not all(
            isinstance(key, str) and key.strip() and isinstance(value, str) and value.strip()
            for key, value in domains.items()
        ):
            raise ValueError("Expected a nonempty domain-to-collection mapping")
        return cls(
            qdrant_url=os.environ["RAG_QDRANT_URL"].rstrip("/"),
            gateway_url=os.environ["RAG_GATEWAY_URL"].rstrip("/"),
            gateway_api_key=os.environ.get("RAG_GATEWAY_API_KEY", ""),
            qdrant_readonly_jwt=os.environ.get("RAG_QDRANT_READONLY_JWT", ""),
            dense_model_a=os.environ["RAG_DENSE_MODEL_A"],
            dense_model_b=os.environ["RAG_DENSE_MODEL_B"],
            rerank_model=os.environ["RAG_RERANK_MODEL"],
            domain_collections=domains,
        )


class HybridRAGBridge:
    """Core read-only 3-way Hybrid RAG bridge decoupled from MCP transport for clean testing."""

    def __init__(
        self,
        config: BridgeConfig,
        sparse_encoder: TurkishSparseEncoder | None = None,
    ) -> None:
        self.config = config
        self.sparse_encoder = sparse_encoder or TurkishSparseEncoder()

    def _qdrant_headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.config.qdrant_readonly_jwt:
            headers["Authorization"] = f"Bearer {self.config.qdrant_readonly_jwt}"
        return headers

    def _gateway_headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.config.gateway_api_key:
            headers["Authorization"] = f"Bearer {self.config.gateway_api_key}"
        return headers

    def list_knowledge_sources(self) -> dict[str, Any]:
        return {
            "domains": sorted(self.config.domain_collections.keys()),
            "read_only": True,
            "reference_only_notice": "Reference documentation only; does not prove live balances or rates.",
        }

    async def _embed(self, client: AsyncHTTPClient, model: str, text: str) -> list[float] | None:
        resp = await client.post(
            f"{self.config.gateway_url}/v1/embeddings",
            headers=self._gateway_headers(),
            json={"model": model, "input": [text]},
            timeout=25.0,
        )
        if resp.status_code != 200:
            return None
        data = resp.json().get("data", [])
        vec = data[0].get("embedding") if data else None
        return vec if isinstance(vec, list) and vec else None

    async def _qdrant_hybrid_rrf(
        self,
        client: AsyncHTTPClient,
        collection: str,
        vec_a: list[float] | None,
        vec_b: list[float] | None,
        sparse_bm25: dict[str, list[Any]],
        limit: int = 12,
    ) -> list[dict[str, Any]]:
        prefetch: list[dict[str, Any]] = []
        fetch_n = max(limit * 2, 20)
        if vec_a:
            prefetch.append({"query": vec_a, "using": "dense_primary", "limit": fetch_n})
        if vec_b:
            prefetch.append({"query": vec_b, "using": "dense_fast", "limit": fetch_n})
        if sparse_bm25.get("indices"):
            prefetch.append({"query": sparse_bm25, "using": "bm25_sparse", "limit": fetch_n})

        if not prefetch:
            return []

        resp = await client.post(
            f"{self.config.qdrant_url}/collections/{collection}/points/query",
            headers=self._qdrant_headers(),
            json={"prefetch": prefetch, "query": {"fusion": "rrf"}, "limit": limit, "with_payload": True},
            timeout=20.0,
        )
        if resp.status_code != 200:
            return []
        return resp.json().get("result", {}).get("points", [])

    async def _rerank(
        self,
        client: AsyncHTTPClient,
        query: str,
        docs: list[dict[str, Any]],
        top_n: int,
    ) -> list[dict[str, Any]]:
        if not docs:
            return []
        passages = [str(d.get("payload", {}).get("text", ""))[:2000] for d in docs]
        resp = await client.post(
            f"{self.config.gateway_url}/v1/rerank",
            headers=self._gateway_headers(),
            json={"model": self.config.rerank_model, "query": query, "documents": passages, "top_n": top_n},
            timeout=25.0,
        )
        if resp.status_code != 200:
            return docs[:top_n]
        results = resp.json().get("results", [])
        ordered: list[dict[str, Any]] = []
        for item in results:
            idx = item.get("index")
            if isinstance(idx, int) and 0 <= idx < len(docs):
                hit = dict(docs[idx])
                hit["rerank_score"] = item.get("relevance_score")
                ordered.append(hit)
        return (ordered or docs)[:top_n]

    async def search_knowledge(
        self,
        client: AsyncHTTPClient,
        query: str,
        *,
        domains: list[str] | None = None,
        top_k: int = 6,
    ) -> dict[str, Any]:
        available = self.config.domain_collections
        requested = available if domains is None else domains
        selected = list(dict.fromkeys(d for d in requested if d in available))
        if not query.strip():
            return {"query": query, "domains_searched": [], "hits": [], "error": "Empty query."}
        if not selected:
            return {"query": query, "domains_searched": [], "hits": [], "error": "No authorized domain selected."}
        top_k = max(1, min(top_k, 12))

        vec_a, vec_b = await asyncio.gather(
            self._embed(client, self.config.dense_model_a, query),
            self._embed(client, self.config.dense_model_b, f"query: {query}"),
        )
        sparse = self.sparse_encoder.encode_query(query)
        batches = await asyncio.gather(
            *[
                self._qdrant_hybrid_rrf(client, self.config.domain_collections[d], vec_a, vec_b, sparse)
                for d in selected
            ]
        )
        candidates = [
            dict(point, domain=domain)
            for domain, batch in zip(selected, batches, strict=True)
            for point in batch
        ]
        reranked = await self._rerank(client, query, candidates, top_n=top_k)

        return {
            "query": query,
            "domains_searched": selected,
            "reference_only_notice": "Reference documentation only; does not prove live balances or rates.",
            "hits": [
                {
                    "domain": h["domain"],
                    "source_path": h.get("payload", {}).get("source_path", ""),
                    "section_path": h.get("payload", {}).get("section_path", ""),
                    "chunk_index": h.get("payload", {}).get("chunk_index", 0),
                    "rerank_score": h.get("rerank_score"),
                    "excerpt": str(h.get("payload", {}).get("text", ""))[:1200],
                }
                for h in reranked
            ],
        }

    async def read_knowledge_document(
        self,
        client: AsyncHTTPClient,
        *,
        domain: str,
        source_path: str,
        start_chunk: int = 0,
        max_chunks: int = 10,
    ) -> dict[str, Any]:
        """Paginate sequential chunks of an authorized reference document from Qdrant."""
        if domain not in self.config.domain_collections:
            return {"error": f"Unauthorized or unknown domain '{domain}'.", "chunks": []}

        collection = self.config.domain_collections[domain]
        start_chunk = max(0, start_chunk)
        max_chunks = max(1, min(max_chunks, 25))

        resp = await client.post(
            f"{self.config.qdrant_url}/collections/{collection}/points/scroll",
            headers=self._qdrant_headers(),
            json={
                "filter": {"must": [
                    {"key": "source_path", "match": {"value": source_path}},
                    {"key": "chunk_index", "range": {"gte": start_chunk}},
                ]},
                "order_by": {"key": "chunk_index", "direction": "asc"},
                "limit": max_chunks + 1,
                "with_payload": True,
                "with_vector": False,
            },
            timeout=20.0,
        )
        if resp.status_code != 200:
            return {"error": f"Document scroll failed with HTTP {resp.status_code}.", "chunks": []}

        # chunk_index is a unique integer per source, with a Qdrant range index.
        # The extra result supplies a cursor even when chunk numbers have gaps.
        points = resp.json().get("result", {}).get("points")
        if not isinstance(points, list):
            raise ValueError("No points array in scroll response")
        indices = [p["payload"]["chunk_index"] for p in points]
        if (any(type(i) is not int or i < start_chunk for i in indices)
                or indices != sorted(set(indices))):
            raise ValueError("Expected ordered, unique chunk indices for this document")
        page = points[:max_chunks]
        has_more = len(points) > max_chunks

        return {
            "domain": domain,
            "source_path": source_path,
            "start_chunk": start_chunk,
            "returned_chunks": len(page),
            "has_more": has_more,
            "next_chunk": indices[max_chunks] if has_more else None,
            "reference_only_notice": "Reference documentation only; does not prove live balances or rates.",
            "chunks": [
                {
                    "chunk_index": int(pt.get("payload", {}).get("chunk_index", 0)),
                    "section_path": pt.get("payload", {}).get("section_path", ""),
                    "text": str(pt.get("payload", {}).get("text", "")),
                }
                for pt in page
            ],
        }


def build_mcp_server(config: BridgeConfig | None = None) -> Any:  # pragma: no cover
    """Attach HybridRAGBridge's three read-only tools to the official MCPServer."""
    try:
        import httpx
        from mcp.server import MCPServer
        from mcp.types import ToolAnnotations
    except ImportError as exc:
        raise RuntimeError("The adapter requires mcp 2.x and httpx. See code/README.md.") from exc

    bridge = HybridRAGBridge(config or BridgeConfig.from_env())
    server = MCPServer(
        name="enterprise_knowledge_rag",
        instructions=SERVER_INSTRUCTIONS,
        version="1.0.0",
    )
    ro = ToolAnnotations(
        read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False,
    )

    @server.tool(annotations=ro)
    async def list_knowledge_sources() -> dict[str, Any]:
        """List authorized read-only knowledge domains exposed by this server."""
        return bridge.list_knowledge_sources()

    @server.tool(annotations=ro)
    async def search_knowledge(
        query: str,
        domains: list[str] | None = None,
        top_k: int = 6,
    ) -> dict[str, Any]:
        """Run 3-way Hybrid RAG (Dual dense + weighted sparse features -> Qdrant RRF -> Cross-Encoder Rerank)."""
        async with httpx.AsyncClient() as client:
            return await bridge.search_knowledge(client, query, domains=domains, top_k=top_k)

    @server.tool(annotations=ro)
    async def read_knowledge_document(
        domain: str,
        source_path: str,
        start_chunk: int = 0,
        max_chunks: int = 10,
    ) -> dict[str, Any]:
        """Read sequential chunks of an authorized reference document by source_path."""
        async with httpx.AsyncClient() as client:
            return await bridge.read_knowledge_document(
                client,
                domain=domain,
                source_path=source_path,
                start_chunk=start_chunk,
                max_chunks=max_chunks,
            )

    return server


if __name__ == "__main__":  # pragma: no cover
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check local imports without network or configuration")
    if parser.parse_args().check:
        print("Offline adapter imports OK. Live dependencies and services were not checked.")
    else:
        build_mcp_server().run()
