# 6. When matching rules stopped helping

Our first prototype matched bank transfers, cash, card settlements, inventory, custody and shipments. When a case failed, we added a rule and tried the next batch. The [results by round](../data/reconciliation_trajectory.csv) show how often those rules worked on different cases.

## Six later evaluations

Each round used 27 synthetic multi-source cases. This branch made no language model calls.

| Round | Passed | Percent | Critical errors | Unnecessary stops |
|---|---:|---:|---:|---:|
| REAL9-C | 18 | 66.7% | 4 | 4 |
| REAL10-C | 13 | 48.1% | 8 | 4 |
| REAL11-C | 14 | 51.9% | 3 | 8 |
| REAL12-C | 22 | 81.5% | 1 | 1 |
| REAL13-C | 24 | 88.9% | 0 | 0 |
| REAL14-C | 15 | 55.6% | 3 | 2 |

Earlier BIZ rounds are in the CSV. An early 23/24 result in BIZ4-C survived in the record even after a separate probe found double counting. The same distinction mattered in REAL13-C. The round cleared its initial threshold, but later probes found two double-counting defects. Acceptance was suspended. Neither finding was added to the frozen score.

## A failure that changed the design

A cash count took place on one date. An employee described a deposit on an earlier date. The available bank statement covered only the count date. Our rules declared a shortfall. The statement could not resolve the claim. A change addressed the reported phrasing, but related date and wording variants still failed.

Other failures involved matching people by initials, confusing separate legs of one transfer and treating a shipment note as conclusive evidence. A label such as “possible” did little good when the explanation connected unrelated records.

## What we learned

The team stopped extending this particular parser. We kept deterministic arithmetic and wanted the assistant to seek contrary evidence before explaining a discrepancy. Both the software and the cases changed, and the grading key had gaps. We could not isolate a single cause for the change in scores.
