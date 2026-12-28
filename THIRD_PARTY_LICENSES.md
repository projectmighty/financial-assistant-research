# Sources and third-party licenses

This inventory covers references and runtime dependencies. The [repository licenses](LICENSE.md) cover the contributors’ own material.

## Optional packages and runtime

| Component | Upstream terms | Use |
|---|---|---|
| [Python](https://docs.python.org/3/license.html) | PSF License and included notices | Standard library for table checks and offline tests |
| [MCP Python SDK 2.4.1](https://pypi.org/project/mcp/2.4.1/) | MIT | Optional adapter and registration test |
| [HTTPX 0.29.0](https://github.com/encode/httpx/blob/master/LICENSE.md) | BSD-3-Clause | Optional HTTP client |
| [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) | MIT | External runtime in the document trial |
| [SGLang](https://github.com/sgl-project/sglang/blob/main/LICENSE) | Apache-2.0 | Historical DeepSeek serving runtime |
| [vLLM](https://github.com/vllm-project/vllm/blob/main/LICENSE) | Apache-2.0 | Historical Qwen serving runtime |
| [Qdrant](https://github.com/qdrant/qdrant) | Apache-2.0 | External vector database |
| [PostgreSQL](https://www.postgresql.org/about/licence/) | PostgreSQL License | Historical data layer |
| [LiteLLM](https://github.com/BerriAI/litellm/blob/main/LICENSE) | MIT for the covered core. Separate terms for the enterprise directory. | Historical gateway |

The two pinned developer dependencies identify versions tested with the example. They do not reconstruct the original environment. The archive includes no dependency bundles, model weights, third-party datasets or paper figures. Verify the exact distribution and its notices before redistributing third-party material.

## Model references

| Checkpoint | License on linked card |
|---|---|
| [deepseek-ai/DeepSeek-V4.1-Flash-1214](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214) | MIT |
| [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) | Apache-2.0 |
| [Qwen/Qwen4-35B-A3B-FP8](https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8) | Apache-2.0 |
| [nvidia/Qwen3.6-35B-A3B-NVFP4](https://huggingface.co/nvidia/Qwen3.6-35B-A3B-NVFP4) | Apache-2.0 |
| [microsoft/harrier-oss-v1-27b](https://huggingface.co/microsoft/harrier-oss-v1-27b) | MIT |

### Retrieval model identification

The recorded model names correspond to the following NVIDIA releases.

| Task | Model | License on linked card |
|---|---|---|
| Embedding | [nvidia/Nemotron-3.5-Embed-1B-NVFP4](https://huggingface.co/nvidia/Nemotron-3.5-Embed-1B-NVFP4) | OpenMDW-1.1 |
| Reranking | [nvidia/Nemotron-3.5-Rerank-8B-BF16](https://huggingface.co/nvidia/Nemotron-3.5-Rerank-8B-BF16) | OpenMDW-1.1 |

Both cards also identify Apache-2.0 terms for the underlying Ministral models. The model names establish which repositories were configured. The exact revisions and weight checksums for each retrieval request are unknown.

See the [model labels](docs/01-tasks-and-models.md) and [literature references](docs/08-open-problems-and-future-work.md).
