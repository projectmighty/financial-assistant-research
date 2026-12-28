# Offline checks and example implementations

Run from the repository root with Python 3.10 or newer. The standard library covers the statistics and offline tests. The optional SDK registration test skips when its two dependencies are absent.

```sh
python code/evaluation_tools/reproduce_stats.py
python -m unittest discover -s code -p "test_*.py" -v
python code/mcp_hybrid_rag_bridge/server_reference.py --check
python -m code.mcp_hybrid_rag_bridge.server_reference --check
```

The last two commands check the import paths without loading a gateway, model, live server or configuration. The [data guide](../data/README.md) identifies which results are supported by binary outcomes. These examples were extracted from the research. They are not the original benchmark runner.

## Financial checks

[verifier_invariants.py](financial_invariants/verifier_invariants.py) returns a decision for a list of structured claims. A caller must handle each downgrade and render the resulting response. The example does not rewrite the user's text.

| Topic | What the example checks | What it assumes or omits |
|---|---|---|
| Scope | Supplied store grants, cited records and selected domain combinations | Caller identity, company and role projection happen elsewhere. |
| Numbers | A finite Decimal-compatible claim amount and selected matching rows or receipts | No full transaction binding or historical two-execution protocol. The caller supplies validated source amounts. |
| Publication | Write-intent flag and a small list of accusation patterns | No transaction executor, approval workflow or comprehensive natural-language review. |
| Conservation | Selected positive single-record allocations | No general ledger balancing, transfer-pair reconciliation or multi-record allocation. |
| Coverage | Supplied windows for certain absence claims | Caller must establish relevant sources and normalize calendar dates. |
| Explanation | Selected uncorroborated sources and reported contradictions | Cannot establish cause, direction or factual completeness of prose. |

## Turkish tool ranking

[hybrid_tool_ranker.py](turkish_bm25/hybrid_tool_ranker.py) filters candidate tools using supplied roles, then scores lexical features with BM25 and optionally combines an external dense ranking using reciprocal rank fusion. Corpus statistics are built over the supplied catalog. Use unique names. Role assignment belongs to the caller.

The tokenizer applies Turkish lowercasing and then ASCII folding, so some distinctions disappear. A five-character prefix is a heuristic, not a morphological analysis. There is no consonant-skeleton experiment in this example. Empty queries and lexical queries with zero evidence yield no suggestions unless a nonempty query has supporting dense candidates.

## Optional document adapter

For SDK registration or stdio use, install the [pinned dependencies](mcp_hybrid_rag_bridge/requirements.txt) in a separate Python 3.11+ environment. The registration test creates a server and lists tools in memory without calling external services.

```sh
python -m pip install -r code/mcp_hybrid_rag_bridge/requirements.txt
python -m unittest discover -s code -p "test_server_reference.py" -v
```

[server_reference.py](mcp_hybrid_rag_bridge/server_reference.py) assumes an existing, appropriately scoped collection and compatible gateway. Set the following only in the intended runtime environment.

| Environment variable | Meaning |
|---|---|
| `RAG_QDRANT_URL`, `RAG_GATEWAY_URL` | Base URLs for the index and inference gateway |
| `RAG_DENSE_MODEL_A`, `RAG_DENSE_MODEL_B`, `RAG_RERANK_MODEL` | Gateway model identifiers |
| `RAG_DOMAIN_COLLECTIONS_JSON` | Nonempty domain-to-collection JSON object, for example `{"manuals":"example_docs"}` |
| `RAG_GATEWAY_API_KEY`, `RAG_QDRANT_READONLY_JWT` | Optional backend credentials supplied by the operator |

Start the configured stdio adapter with `python -m code.mcp_hybrid_rag_bridge.server_reference`. It exposes `list_knowledge_sources`, `search_knowledge` and `read_knowledge_document`. No production deployment or indexing process is included.

- The collection needs named vectors `dense_primary`, `dense_fast` and `bm25_sparse`. Query weights use term frequency and optional IDF. Without corpus artifacts the encoder uses hashed features and fixed weights. The index must use compatible preprocessing and feature IDs. The gateway must handle any additional model-specific instructions.
- Fusion runs within each collection, then the gateway reranks combined candidates. Some unsuccessful HTTP responses produce partial search results or a fallback order. This example does not report full service health.
- Documents need `source_path`, `section_path`, `text` and a unique, increasing integer `chunk_index` per source. Configure a Qdrant integer range index for [payload ordering](https://qdrant.tech/documentation/manage-data/points/). Use `next_chunk` as the next inclusive `start_chunk`. The adapter orders before applying the limit and requests one extra result. It assumes the document stays stable across requests.
- The offline test doubles cover ranking, provenance and paging, including shuffled physical IDs and gaps. They do not test a real vector database, embedding service or role system. Tool annotations express intent. The operator is responsible for backend permissions and caller-specific data projection.
