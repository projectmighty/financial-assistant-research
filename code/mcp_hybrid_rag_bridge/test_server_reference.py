"""Offline stdlib unit tests for the Thin Read-Only 3-Way Hybrid RAG MCP Bridge."""
from __future__ import annotations

import asyncio
from importlib.util import find_spec
from dataclasses import dataclass
import unittest
from typing import Any

from code.mcp_hybrid_rag_bridge.server_reference import (
    BridgeConfig,
    HybridRAGBridge,
    TurkishSparseEncoder,
    build_mcp_server,
)


@dataclass
class _FakeResponse:
    status_code: int
    payload: Any

    def json(self) -> Any:
        return self.payload


class _FakeAsyncHTTPClient:
    """In-memory test double verifying exact 3-way RRF prefetch, rerank, and scroll payloads."""

    def __init__(self) -> None:
        self.requests: list[tuple[str, dict[str, Any]]] = []

    async def post(
        self,
        url: str,
        *,
        headers: dict[str, str],
        json: dict[str, Any],
        timeout: float,
    ) -> _FakeResponse:
        self.requests.append((url, json))
        if url.endswith("/v1/embeddings"):
            return _FakeResponse(200, {"data": [{"embedding": [0.1, 0.2, 0.3]}]})
        if url.endswith("/points/query"):
            return _FakeResponse(
                200,
                {
                    "result": {
                        "points": [
                            {
                                "id": "p1",
                                "payload": {
                                    "source_path": "rules/pos-policy.md",
                                    "section_path": "POS > Ceiling",
                                    "chunk_index": 0,
                                    "text": "POS commission ceiling is reference policy only.",
                                },
                            },
                            {
                                "id": "p2",
                                "payload": {
                                    "source_path": "rules/gold-vat.md",
                                    "section_path": "VAT > Calculation",
                                    "chunk_index": 1,
                                    "text": "Example invoice policy for the fictional catalog.",
                                },
                            },
                        ]
                    }
                },
            )
        if url.endswith("/v1/rerank"):
            # Flip order to prove reranker ordering is honored
            return _FakeResponse(
                200,
                {"results": [{"index": 1, "relevance_score": 0.94}, {"index": 0, "relevance_score": 0.41}]},
            )
        if url.endswith("/points/scroll"):
            # Physical point order is unrelated to source order.
            ids = [2, 0, 3, 1, 4, 5]
            filters = json["filter"]["must"]
            start = next((f["range"]["gte"] for f in filters if f["key"] == "chunk_index"), 0)
            if json.get("order_by") == {"key": "chunk_index", "direction": "asc"}:
                ids.sort()
            selected = [i for i in ids if i >= start][:json["limit"]]
            points = [{"payload": {"chunk_index": i, "text": str(i)}} for i in selected]
            return _FakeResponse(200, {"result": {"points": points}})
        return _FakeResponse(404, {})


class TestHybridRAGMCPBridge(unittest.TestCase):
    def setUp(self) -> None:
        self.config = BridgeConfig(
            qdrant_url="https://index.invalid",
            gateway_url="https://gateway.invalid",
            gateway_api_key="",
            qdrant_readonly_jwt="",
            dense_model_a="harrier-oss-v1-27b",
            dense_model_b="nemotron-embed-1b",
            rerank_model="nemotron-rerank-8b",
            domain_collections={"common": "enterprise_common_knowledge"},
        )
        self.bridge = HybridRAGBridge(self.config)

    def test_turkish_sparse_encoder_emits_normalized_indices(self) -> None:
        enc = TurkishSparseEncoder()
        sparse = enc.encode_query("İade faturası KDV ve işçilik matrahı")
        self.assertTrue(len(sparse["indices"]) > 5)
        self.assertEqual(len(sparse["indices"]), len(sparse["values"]))
        self.assertEqual(sparse["indices"], sorted(sparse["indices"]))
        self.assertEqual(enc.encode_query("   "), {"indices": [], "values": []})

    @unittest.skipUnless(find_spec("mcp") and find_spec("httpx"), "optional MCP 2.x and HTTPX")
    def test_sdk_registration_without_backends(self) -> None:
        async def run():
            app = build_mcp_server(self.config)
            tools = await app.list_tools()
            self.assertEqual({t.name for t in tools}, {
                "list_knowledge_sources", "search_knowledge", "read_knowledge_document",
            })
            result = await app.call_tool("list_knowledge_sources", {})
            self.assertFalse(result.is_error)
            self.assertEqual(result.structured_content["domains"], ["common"])

        asyncio.run(run())

    def test_list_knowledge_sources_is_read_only(self) -> None:
        res = self.bridge.list_knowledge_sources()
        self.assertTrue(res["read_only"])
        self.assertEqual(res["domains"], ["common"])

    def test_search_knowledge_executes_3way_rrf_and_rerank(self) -> None:
        client = _FakeAsyncHTTPClient()
        res = asyncio.run(self.bridge.search_knowledge(client, "Altın faturada KDV nasıl hesaplanır?", top_k=2))
        self.assertEqual(res["domains_searched"], ["common"])
        self.assertEqual(len(res["hits"]), 2)
        # Reranker elevated index 1 (gold-vat.md) to rank 0
        self.assertEqual(res["hits"][0]["source_path"], "rules/gold-vat.md")
        self.assertEqual(res["hits"][0]["rerank_score"], 0.94)
        self.assertEqual(res["hits"][0]["domain"], "common")

        # Verify Qdrant received all 3 prefetch legs (dense_primary, dense_fast, bm25_sparse)
        qdrant_calls = [body for url, body in client.requests if url.endswith("/points/query")]
        self.assertEqual(len(qdrant_calls), 1)
        legs = {p["using"] for p in qdrant_calls[0]["prefetch"]}
        self.assertEqual(legs, {"dense_primary", "dense_fast", "bm25_sparse"})

    def test_read_knowledge_document_sorts_and_paginates(self) -> None:
        client = _FakeAsyncHTTPClient()
        res = asyncio.run(
            self.bridge.read_knowledge_document(
                client,
                domain="common",
                source_path="rules/gold-vat.md",
                start_chunk=0,
                max_chunks=2,
            )
        )
        self.assertEqual([c["chunk_index"] for c in res["chunks"]], [0, 1])
        self.assertTrue(res["has_more"])

    def test_scroll_cursor_covers_every_chunk_once(self) -> None:
        client = _FakeAsyncHTTPClient()
        cursor = 0
        seen = []
        for _ in range(3):
            page = asyncio.run(self.bridge.read_knowledge_document(
                client, domain="common", source_path="doc", start_chunk=cursor, max_chunks=2,
            ))
            seen.extend(c["chunk_index"] for c in page["chunks"])
            cursor = page["next_chunk"]
            self.assertEqual(page["has_more"], cursor is not None)
        self.assertIsNone(cursor)
        self.assertEqual(seen, list(range(6)))
        self.assertEqual([body["limit"] for _, body in client.requests], [3, 3, 3])

    def test_cursor_handles_gaps_and_rejects_duplicate_indices(self) -> None:
        class Page:
            async def post(self, *args, **kwargs):
                points = [{"payload": {"chunk_index": i}} for i in indices]
                return _FakeResponse(200, {"result": {"points": points}})

        def read():
            return asyncio.run(self.bridge.read_knowledge_document(
                Page(), domain="common", source_path="doc", max_chunks=2,
            ))

        indices = [1, 5, 9]
        self.assertEqual(read()["next_chunk"], 9)
        indices = [1, 5, 5]
        with self.assertRaises(ValueError):
            read()

    def test_read_knowledge_document_rejects_unauthorized_domain(self) -> None:
        client = _FakeAsyncHTTPClient()
        res = asyncio.run(
            self.bridge.read_knowledge_document(
                client,
                domain="ops_secret",
                source_path="infra/servers.md",
            )
        )
        self.assertIn("error", res)
        self.assertEqual(res["chunks"], [])
        self.assertEqual(len(client.requests), 0)


if __name__ == "__main__":
    unittest.main()
