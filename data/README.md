# How to read the tables

[Sonuçları Türkçe okuyun](../docs/tr-ozet.md) · [English overview](../README.en.md)

The tables contain grades and summaries from development experiments. Where a table gives an outcome for each task, a 1 indicates a pass and a 0 indicates a failure unless the column records a flag.

## Matching cases

Use the case number to compare results within one set. The main matrix, the 22-task retrieval set, the verifier flags and the description comparisons share the same case numbers. They show different views of the same questions. A matching number in a different set does not identify the same question.

The original evaluator's pass bit is used unless a column is marked visible. Visible credit requires all four recorded checks for protocol, status, data and text. Direct responses have only visible credit in the comparison. A pass may represent an appropriate question, refusal or approval preview. It does not necessarily mean a completed calculation.

## File guide

| Files | Source and interpretation |
|---|---|
| [Architecture summary](architecture_matrix_462.csv) · [main outcomes](matrix_outcomes.csv) · [extension outcomes](extension_outcomes.csv) | The main 22 tasks comprise 9 calculations, 9 previews, 2 questions and 2 refusals. The extension has 16, 12, 4 and 4 respectively. Profiles 36, FP and BF are defined in the [model table](../docs/01-tasks-and-models.md). Bfilled completes transport failures. Dfinal is a later replay. |
| [Single checks](verifier_ablation_switches.csv) · [rejection flags](verifier_flags.csv) | One row per baseline, profile and case in the flags table. A 1 in a check column means a rejection. Intersect that column with `passed` to count prior successes lost. The `tool_schema` flag means strict on E and normalized on Etyped. The aggregate risk and candidate-error counts come from the original switch report. |
| [Retrieval summary](rag_ablation_retrieval.csv) · [22](retrieval_main_22.csv) · [12](retrieval_new_12.csv) · [16](retrieval_final_16.csv) | Binary grades per prompt variant. The final table also pairs V6 with its later Exact replay and records the two original release-risk flags. Filter `in_subset=1` for the 15-case sensitivity analysis. Fsafe and FsafeOff replay the guide responses. Compact has a different prompt. |
| [Description comparisons](description_outcomes.csv) | Separately graded prompt variants from the same main tasks. Guide and Single match FguideOff and F2off. Bare is distinct from the F arm. |
| [Three-tool ranking](retrieval_ranking.csv) | Aggregates from the retrieval report. The eligible denominator excludes cases requiring no tool. |
| [FIELD24 summary](field24_models_deepseek.csv) · [outcomes](field24_outcomes.csv) | The `DSDirect` column is visible only. For other arms the main column is verified and the `_visible` column records visible credit. `financial_invalid_or_risk` counts invalid visible answers for direct and a release-risk flag for the other conditions. These measure different events. Proposal diagnostics do not apply to the bare run. |
| [DEV60](dev60.csv) | Grade counts by profile in three pre-existing batches. The Local column in the source report is a replay. Each batch keeps its own first comparator. The 24-task batch here is distinct from FIELD24. |
| [R45](r45.csv) | Evaluator aggregates. The refusal column includes credit for correctly handling missing evidence. The first comparator and the hybrid run used the same requests. |
| [BLIND12](blind12.csv) | Aggregate report on 12 tasks × 3 profiles. Show all attempts and the subset with both results separately. Only aggregate results are available for this set. |
| [Reconciliation](reconciliation_trajectory.csv) | Historical summaries for BIZ and REAL. Each row represents a different batch. The software also evolved. No common success rate is reported. |

## Accounting conventions

- `passed` counts complete rubric matches. `valid_blocked` counts proposals that looked correct but did not execute. `unnecessary_stops` counts questions or refusals on solvable tasks. These categories may overlap. Intent and tool-selection columns diagnose intermediate decisions.
- Money/proof errors, wrong approvals and out-of-scope results are separate indicators. Zero recorded events say little about rare errors. The original evaluator and labels are not included for independent regrading.
- The matrix and retrieval tables retain source call counts and mean tokens. Replays do not add model calls. End-to-end replay latency can differ slightly because local checks were timed again. The FIELD24 `model_calls` column counts new calls, so replay rows show zero. Token totals still refer to the source responses.
- The [statistics script](../code/evaluation_tools/reproduce_stats.py) checks row structure, keys and selected reconciliations. For paired binary comparisons it counts improvements, regressions, shared passes and shared failures within the same rows. It doubles the smaller binomial tail under equal probabilities of gain and loss, capped at one. With no changed pairs it reports no test. Results are exploratory, without multiple-comparison adjustment. Related prompts may also violate independence.
- Aggregate cost, timing, risk labels, coverage judgments and transcription of engineering reports cannot be reconstructed from binary outcomes. The export lets readers check arithmetic without reconstructing the original study environment.
