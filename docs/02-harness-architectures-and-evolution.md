# 2. How the harness evolved

We use *harness* for the code that assembles context, offers tools, executes a proposed action and decides what reaches the user. A model could produce a useful draft and still fail at any of those steps.

## From chat to document search

The first assistant handled messages. We then added document search, combining keyword matches with passages that were similar in meaning. We merged the rankings and scored the candidates again. Later experiments examined when to search and what to show the model.

## Connecting a conversation to a calculation

We moved to a single model for the conversation and tried several ways of passing earlier messages to it. We separated policy documents from worked examples. A value in a worked example could look like an input to the current calculation.

We timed search and tool execution separately. A quick answer sometimes meant that a check had stopped the task before a calculation ran. We began recording those stops. For proposed calculations, we compared the selected inputs with their sources and tested feedback after a rejection.

We also changed the Turkish instructions, tried different reasoning settings and tied tool access to the user's role. As more applications shared the same logic, we put common steps in one place. Each application supplied its own rules for reading records, keeping track of an operation and seeking approval.

## Choosing the next step

We tried written routing rules, matching a request to similar examples and asking a model to choose an action. An early report described 24 to 38 successes across 38 observations on just 14 questions. A separate batch recorded one verified completion among 43 tasks that called for an answer. The questions and software differed. We used these observations to plan [further comparisons](05-benchmarks-and-error-taxonomy.md).

## Seven approaches on the same 22 tasks

| Arm | Design | Passed / 66 | Calculations / 27 | Unnecessary stops |
|---|---|---:|---:|---:|
| H | Existing harness with several checks | 13 | 0 | 44 |
| A | One structured action draft | 26 | 13 | 33 |
| B | Model selects from server-generated candidates | 46 | 14 | 12 |
| C | Link input values to source spans | 22 | 11 | 42 |
| D | Operation graph and second read | 26 | 7 | 38 |
| E | Minimal intervention for studying individual checks | 34 | 4 | 13 |
| F | Supply reference material before the first call | 22 | 11 | 43 |

Each arm used three Qwen profiles. The [matrix](../data/architecture_matrix_462.csv) includes six unresolved transport errors in B. Completing those missing calls gave a separate 49/66 result (Bfilled). FP had no missing calls, so its original grades carry over. Dfinal scored 55/66 on a later replay. Neither replaces a first-pass result. The [outcome table](../data/matrix_outcomes.csv) keeps both follow-ups separate.

A replay with revised input binding (Abound) scored 64/66 on the saved A responses. On a [36-task extension](../data/extension_outcomes.csv) using only profile 36, it scored 30/36, compared with 19/36 for A. The comparison measures the effect of processing those particular drafts. We have no estimate here for fresh generations on an unknown workload.

## Following up on failures

We examined single-call tasks and [reconciliation](06-reconciliation.md) in parallel. We then tried [manual investigations and optional document search](07-manual-experiments.md). Those trials used different tasks and scoring rules.
