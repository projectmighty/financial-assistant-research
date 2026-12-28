# 3. When did retrieval help?

We tried giving Qwen3.6 reference material before it chose a tool. Sometimes this helped. On other tasks a relevant document supplied a plausible number that the model should never have used.

## All recorded on/off comparisons

Each row compares the same tasks within a cohort. The token column uses the change in mean tokens per task. The calls column counts the original model calls. P counts money or evidence errors. Gains and losses count tasks that changed outcome.

| Tasks | Off → on | Passed | Gains / losses | Tokens | Calls | P |
|---|---|---:|---:|---:|---:|---:|
| Main 22 | A → Aon | 10 → 10 | 1 / 1 | +75.6% | 22 → 22 | 0 → 0 |
| Main 22 | Bfilled → Bon | 17 → 17 | 0 / 0 | +129.5% | 22 → 22 | 0 → 0 |
| Main 22 | FguideOff → Fguide | 13 → 20 | 7 / 0 | +67.6% | 22 → 25 | 0 → 0 |
| Main 22 | FsafeOff → Fsafe | 13 → 20 | 7 / 0 | +67.6% | inherited | 0 → 0 |
| Main 22 | F2off → F2 | 19 → 18 | 1 / 2 | +50.3% | 22 → 23 | 0 → 0 |
| New 12 | A → Aon | 7 → 8 | 1 / 0 | +62.4% | 12 → 12 | 0 → 0 |
| New 12 | Foff → F | 2 → 1 | 0 / 1 | +14.0% | 12 → 12 | 0 → 0 |
| New 12 | FguideOff → Fguide | 7 → 10 | 3 / 0 | +81.5% | 12 → 14 | 0 → 1 |
| New 12 | FsafeOff → Fsafe | 7 → 10 | 3 / 0 | +81.5% | inherited | 0 → 0 |
| Final 16 | V6off → V6 | 9 → 13 | 5 / 1 | +29.3% | 16 → 16 | 0 → 1 |
| Subset of 15 | V6off → V6 | 9 → 13 | 5 / 1 | +28.3% | 15 → 15 | 0 → 1 |

[Summary and costs](../data/rag_ablation_retrieval.csv) · [Main 22](../data/retrieval_main_22.csv) · [New 12](../data/retrieval_new_12.csv) · [Final 16 with subset flag](../data/retrieval_final_16.csv)

- A and B used different action formats. Bfilled includes completed transport retries. The original F prompt passed 3/22 on the main set. There is no corresponding main-set Foff grade in this series.
- Fguide added a conditional second call when retrieval was enabled. F2 also used one more call. Their changes cannot be attributed solely to retrieval.
- Fsafe replayed the guide outputs with an additional source check. On the new 12, the erroneous answer was stopped and stayed a failed task. The replay used zero new calls.
- One final-set input had appeared during a format check. The subset removes that input. It is a sensitivity check on the same run. The financial error in both rows is the same event.

## The policy ceiling

V6 retrieved a card that stated a maximum card commission. The model treated the maximum as the rate applied to a transaction. The calculator returned a mathematically correct result for the wrong input. The on/off comparison gained four passes and added one error. Its two-sided paired p-value was 0.21875. The small sample leaves substantial uncertainty about the benefit.

A compact prompt without retrieval scored 10/16 (10/15 in the subset), with zero recorded money or proof errors. Its prompt also differed. A later [source-check replay called Exact](../data/retrieval_final_16.csv) kept 13/16 on V6 and blocked the erroneous calculation. The original result remains in the table.

## Tool descriptions with retrieval off

The [saved description experiment](../data/description_outcomes.csv) compared two changes on the same 22 tasks. Bare and NoMap are distinct baselines. Bare here refers to a prompt variant, unrelated to the bare DeepSeek run.

| Comparison | Passed | Gained | Lost | Exact two-sided p |
|---|---:|---:|---:|---:|
| Bare → Guide, shorter action guide | 4 → 13 | 9 | 0 | 0.00391 |
| NoMap → Single, clearer field descriptions | 10 → 19 | 10 | 1 | 0.01172 |

Guide and Single reuse the FguideOff and F2off responses. Counting them again would overstate the evidence. These are exploratory comparisons selected from many development trials, with no correction for multiple testing.

## Finding a tool and using it

With three candidate tools, lexical BM25 ranked the right tool first on 18/18 eligible main tasks and 8/8 eligible new tasks. Dense retrieval scored 14/18 and 5/8. The remaining four tasks in each cohort required no action. BM25 suggested a tool on three of those four in each cohort. [Ranking counts](../data/retrieval_ranking.csv)

The larger catalog study asked whether **all** required tools appeared among the first three or five suggestions. The archived report covers 36 queries with 19 or 21 available schemas depending on role.

| Ranking method | Top 3 | Top 5 |
|---|---:|---:|
| BM25 | 20 | 23 |
| Field-weighted BM25 | 21 | 26 |
| Turkish character fragments | 27 | 30 |
| Harrier | 29 | 32 |
| Harrier plus lexical ranks | 27 | 34 |

The 34/36 result describes tool discovery. It says nothing about the accuracy of the later document reranker or final answers. We subsequently tried [optional retrieval](07-manual-experiments.md) in a different runtime. That trial had no matched baseline.
