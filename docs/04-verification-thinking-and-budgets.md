# 4. What the checks stopped

A numeric answer could fail because a proposed input was wrong, because execution evidence was incomplete or because an intermediate check rejected an otherwise successful draft. We used saved outputs to distinguish some of these cases.

## One check at a time

The E run passed 34/66. Reinterpreting numeric tokens as decimal strings gave Etyped 41/66 with two money or evidence errors. Each single-check experiment began from its own baseline. A blocked row could lose a pass but could not earn credit for a newly generated clarification.

| Baseline and check | Applied | Blocked | Financial risks caught | Passes lost / baseline passes | Change across 66 observations |
|---|---:|---:|---:|---:|---:|
| E, strict type check | 38 | 35 | 0 | 21/34 | −31.8 pp |
| Etyped, normalized type check | 38 | 7 | 2 | 0/41 | 0.0 pp |
| Etyped, figure_guard | 62 | 43 | 2 | 26/41 | −39.4 pp |
| Etyped, ground_preview_proposal | 29 | 20 | 0 | 18/41 | −27.3 pp |
| Etyped, preview_direct | 29 | 20 | 0 | 18/41 | −27.3 pp |
| Etyped, forward_commission | 9 | 6 | 2 | 1/41 | −1.5 pp |

For example, 26/41 is 63.4% of the baseline passes. The change in overall score was 26/66, or 39.4 percentage points. The same output can trigger more than one check. The figures cannot be added. [All 28 results](../data/verifier_ablation_switches.csv) · [Which rows each check rejected](../data/verifier_flags.csv)

### Why 15 and 18 both appear

The figure_guard simulation removed 26 of 41 passes, leaving 15. A different replay, Eguard, scored 18/66. Its recorded implementation normalized arguments and checked supported requests, schema and alignment with the source. It did not apply every check in the table.

### Ebound had a cost

| Set | Etyped → Ebound passes | Money/proof errors | Unnecessary stops |
|---|---:|---:|---:|
| Main, 66 observations | 41 → 41 | 2 → 0 | 13 → 19 |
| Extension, 36 tasks | 24 → 24 | 5 → 0 | 7 → 12 |

A stop and a failed task can refer to the same observation. Equal pass totals do not imply an unchanged user experience. [Matrix and extension](../data/architecture_matrix_462.csv)

## Reasoning under an output limit

The DeepSeek standard and low-effort conditions each received 24 tasks. Each generated 23 model calls. The low-effort condition recorded four length terminations in those 23 calls under a 1,536-token limit. It completed 12/24 tasks, compared with 14/24 in the standard condition. The total rose from 28,907 to 49,591 tokens (+71.6%). Median time rose from 2.43 to 19.06 seconds. We did not test whether a larger allowance would recover those tasks. [FIELD24](../data/field24_models_deepseek.csv)

In an earlier 24-task experiment, a mandatory second read coincided with a drop from 16 to 7 passes on BF and from 16 to 8 on FP. A separate repair trial spent eight extra calls without an additional pass. These figures come from the engineering report. The second-read experiment used a different set from FIELD24.

## What the example code covers

The historical calculation path required two separate execution records tied to the same request. The [example checker](../code/financial_invariants/verifier_invariants.py) illustrates selected consistency checks on inputs prepared by another component. It accepts a matching receipt or source amount in some cases. It lacks the historical two-execution contract. The [implementation notes](../code/README.md) describe the remaining gaps.
