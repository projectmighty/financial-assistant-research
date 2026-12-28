# 1. What we asked the assistant to do

The work started with operational questions in Turkish. A clerk might report a physical count, correct a quantity mid-conversation or ask whether a transfer explains a discrepancy. We used synthetic cases involving cash, precious-metal inventories, card settlements, invoices, custody and shipments.

## How we defined a useful answer

The expected response varied by task. A calculation needed the right inputs, units, result and execution evidence. A preview had to stop for a human decision. A clarification had to request information that was actually missing. A refusal was useful when the requested action fell outside the available authority or evidence.

Two distinctions mattered throughout. A policy can set a maximum commission without identifying the rate charged on a sale. A bank statement can establish a deposit without establishing how it was recorded in a commercial or statutory ledger. We wanted the assistant to distinguish these sources. Both the implementation and the scoring criteria sometimes missed that distinction.

## Evidence conventions

- **Measured** means a result in the linked tables. We distinguish individual grades from aggregates transcribed from reports.
- **Engineering interpretation** means our reading of those results, including decisions to change the design.
- **Open question** means a comparison we have yet to run.

## Reading the model labels

The tables use short labels for the model settings. The two Qwen4 settings belong to the same family.

| Label | Model in the results |
|---|---|
| 36 | Qwen3.6 NVFP4 |
| FP | Qwen4 FP8 |
| BF | Qwen4 BF16 |
| DS | DeepSeek V4.1 Flash |

The [model inventory](../THIRD_PARTY_LICENSES.md) identifies the upstream releases. The [24-task comparison](05-benchmarks-and-error-taxonomy.md#field24) reports outcomes for each setting.

## Reading latency

A response time includes the surrounding software. A short response might mean a check stopped a calculation early. The [timing results](../data/field24_models_deepseek.csv) describe individual experiments. They cannot establish how fast a model would run on another system. The [main matrix](../data/architecture_matrix_462.csv) gives separate timing summaries for each setting. The median of those medians would not recover the pooled median.
