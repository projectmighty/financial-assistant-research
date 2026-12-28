# Building a local financial assistant in Turkish

[Türkçe](README.md) · [Experiment tables](data/README.md) · [Code and tests](code/README.md)

A store reports a cash shortfall. Someone remembers making a deposit the previous day. The bank statement covers today. Can an assistant conclude that the money is missing?

An early version did. It compared amounts without checking that the statement covered the reported deposit date. A better next step would have been to request the missing statement. That distinction between arithmetic, evidence and a useful next question shaped this project.

This is a retrospective on a Turkish-language assistant for multi-store retail finance. The engineering history runs from a messaging assistant through several custom runtimes to a trial of an existing agent runtime with document tools. The scored tasks used synthetic data. We did not establish readiness for financial use.

**Hardware** · 8 × NVIDIA DGX Spark

## What changed our minds

| Question | Observation | What remains uncertain |
|---|---|---|
| Did more checks help? | On 66 saved drafts, one numeric text check removed 26 of 41 passes. A separate source and type check kept 41 passes and increased unnecessary stops from 13 to 19. | How to protect the final answer without discarding useful partial findings. |
| Did retrieving documents before each call help? | Two 22-task comparisons were unchanged. A third lost one pass. A 16-task comparison gained four passes and introduced one financial error. Other gains involved extra calls. | Which tasks benefit from retrieval alone. [All comparisons](docs/03-rag-discovery-and-retrieval.md) |
| Did changing the model change which tasks passed? | Two Qwen4 configurations and a DeepSeek configuration passed the same 14 of 24 tasks. | The experiment cannot isolate the effects of model, serving configuration, task selection and harness. |
| Could rules explain discrepancies? | The matching code passed 24 of 27 cases in one round and 15 of 27 in the next. The cases changed between rounds. | Whether a tool-using model can investigate unfamiliar combinations more reliably. |

## Reading the evidence

The first matrix contains **22 tasks × 3 model configurations × 7 arms = 462 observations**. Repeating a task across arms does not create independent tasks. An offline replay applies revised logic to a saved model response. We keep the original grade even when later work resolves a failure.

The archive includes task-level pass/fail rows, aggregate results and small Python examples. It omits the original prompts, grading keys, internal systems and unopened evaluations. You can check the published arithmetic and paired comparisons locally. The files cannot reproduce inference or independently establish that a grade was correct.

## Research notes

1. [Tasks, model profiles and grading](docs/01-tasks-and-models.md)
2. [How the assistant evolved](docs/02-harness-architectures-and-evolution.md)
3. [Retrieval, tool descriptions and the policy ceiling error](docs/03-rag-discovery-and-retrieval.md)
4. [Verification, unnecessary stops and reasoning budgets](docs/04-verification-thinking-and-budgets.md)
5. [Results by cohort and how we assigned errors](docs/05-benchmarks-and-error-taxonomy.md)
6. [Reconciliation and the limits of the tested rules](docs/06-reconciliation.md)
7. [Manual experiments and the document search trial](docs/07-manual-experiments.md)
8. [Open questions and related work](docs/08-open-problems-and-future-work.md)

See the [architecture diagrams](diagrams/architecture-diagrams.md) and [third-party inventory](THIRD_PARTY_LICENSES.md).

## Licenses

The code is licensed under [MIT](LICENSE-MIT). The research text, diagrams and tables are licensed under [CC BY 4.0](LICENSE-CC-BY-4.0). See [scope and attribution](LICENSE.md).
