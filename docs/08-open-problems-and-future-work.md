# 8. Questions still open

## Financial investigation

The proposed S1 evaluation calls for 40 synthetic problems across eight families, with a direct response, tools and tools plus checks as separate conditions. The plan includes grading the visible explanation. We have not run this comparison on the local models.

What would show that the new design helped?

- Compare the same model on the same problems with one call and with multiple calls. Record retrieval, tool use, interruptions, tokens and time separately.
- Grade monetary accuracy, evidence coverage, appropriate questions and unsupported explanations separately. Distinguish a corrected transaction from a new transaction.
- Track the number of valid outcomes each check removes. Decide how to adjudicate partial answers before opening the results.
- Test cross-turn behavior and concurrent requests over sustained sessions. Short bursts do not establish multi-user capacity.

## What a zero count means

If independent trials share a fixed error probability, observing zero errors in `n` trials gives a one-sided 95% exact upper confidence limit of `1 − 0.05^(1/n)`. For 24 and 45 hypothetical independent trials the limits are 11.73% and 6.44%. With 149 they fall just below 2%. Related phrasings, repeated models and changes after inspection make the independence and sampling assumptions questionable here. This calculation does not certify deployment safety.

## Reading that informed our decisions

The following sources motivated questions. None supplied grades for our local tasks.

- [Program of Thoughts](https://arxiv.org/abs/2211.12588) separates numerical computation from language reasoning. [FinQA](https://arxiv.org/abs/2109.00122) and [ConvFinQA](https://arxiv.org/abs/2210.03849) provide examples of financial reasoning and conversational carryover. They do not test our particular ledgers.
- [τ-bench](https://arxiv.org/abs/2406.12045) and [FinToolBench](https://arxiv.org/abs/2603.08262) address tool interaction. [FinLFQA](https://arxiv.org/abs/2510.06426) raises questions about attributing long answers to evidence. We did not run these public benchmarks.
- Anthropic's [Writing effective tools for agents — with agents](https://www.anthropic.com/research/writing-tools-for-agents) (September 11, 2025) and [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) (January 9, 2026) discuss tool descriptions and evaluation design.
- Microsoft's [Freehand: The Bitter Lesson Comes to Agent Harnesses](https://www.microsoft.com/en-us/research/publication/freehand-the-bitter-lesson-comes-to-agent-harnesses/) (December 2026) compares runtime choices in other settings. Google's [Harness²](https://arxiv.org/abs/2610.14224) studies recursive improvement of agent harnesses. The proposal to separate financial verification from the runtime is our interpretation.

### A separate line of inquiry

The literature review also considered how one might distinguish a store-specific change from a common shock. No representation-learning method below ran in the financial pipeline.

| Source and first submission | What it supports |
|---|---|
| [JEPA pretraining for time series](https://arxiv.org/abs/2609.31680), Sep 16, 2026 | Outcomes varied across backbones, so we would need a simple baseline before trying learned representations. |
| [SADL](https://arxiv.org/abs/2611.21596), Nov 16, 2026 | A training objective addresses representation collapse. Measuring effective rank on existing embeddings is a separate, untested idea here. |
| [INTACT](https://arxiv.org/abs/2607.26056), Jul 28, 2026 | Search-free visual control prompted discussion of routing. The paper does not validate a financial tool selector. |
| [Market-Conditioned JEPA](https://arxiv.org/html/2611.13572v1), Nov 10, 2026 | Data span 2015–2025. Pretraining used decision times before July 2022, and the authors reported tests for 2023–2025. The eleven years describe the data span. |

A possible first experiment would compare each store with the remaining stores after accounting for observable price and currency changes. A small retail panel differs substantially from the equity universe in that last paper. The idea has no measured result here.
