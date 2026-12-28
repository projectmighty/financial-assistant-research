# 7. Manual experiments and a document search trial

## Testing a different way to explain a calculation

We tried giving an investigator read-only records, arithmetic, transaction tracing and ledger differences. We wanted the investigator to consider a competing explanation and to ask for evidence when source coverage was incomplete. The [example checker](../code/README.md) captures only part of that design.

The following table transcribes manual Codex development sessions. A task could span several turns. We graded the visible response as well as the outcome. A dash means that the condition was not separately measured.

| Batch | Tasks | Direct | Free tool use | Fixed template | Calculations with a qualified note |
|---|---:|---:|---:|---:|---:|
| v1, single day | 6 | 6 | 6 | 3 | — |
| v2, multiple days | 3 | 2 | — | 2 | — |
| v3, bank records | 3 | 2 | — | 0 | — |
| v4, closing | 4 | 4 | — | 0 | — |
| v5, cash and card payments | 4 | 3 | — | 0 | 0 |
| v6, revised multi-day handling | 3 | 3 | — | 0 | 3 |

The v2 check that also required the internal log scored 1/3. In v5 the note format hid totals the reader needed. In v6 a revised format preserved verified calculations while explicitly qualifying the explanation. Three successes were enough to motivate another test. They do not establish that this format generalizes. Direct answers could be useful and still assume that two people with matching initials were the same person.

These sessions used different tasks and a different process from the local Qwen and DeepSeek runs. We have no public item-level table for them.

## Trying an existing runtime

Maintaining a custom conversation loop, memory, streaming and tool interface took time away from testing the financial behavior. We tried [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) with three optional document tools. The model could list sources, search, then read more of a selected document. A search hit returned policy text rather than a live balance.

We recorded two separate sessions.

| Session | What was recorded |
|---|---|
| Two-turn chat | Cold time to first token was 11.35 s. On the warm turn it was 0.75 s, with a reported 99.1% cache hit rate. |
| Three-turn document trial | The assistant made 5–9 tool calls per turn. Recorded cache hit rates were 93–97%. It cited sections and declined to supply a live balance that the tools could not retrieve. |

We did not recover a public timing trace or a matched comparison for either session. The second session cannot explain the first session's latency. A single appropriate refusal is weak evidence about future behavior. We did not connect this trial to a live financial ledger or complete a multi-step financial benchmark.
