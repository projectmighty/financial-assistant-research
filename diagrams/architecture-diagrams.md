# Architecture and evaluation

## Development history

```mermaid
flowchart TD
    CHAT["Messaging"] --> SEARCH["Document search"]
    SEARCH --> CHECKS["Conversation history and calculation checks"]
    CHECKS --> SHARED["Shared tools and role-based access"]
    SHARED --> A["Seven approaches on the same 22 tasks"]
    A --> F["Single-call financial evaluation"]
    A --> R["Rule-based reconciliation"]
    F --> P["Manual experiments"]
    R --> P
    P --> D["DeepSeek Harness document trial"]
```

## What a grade can hide

```mermaid
flowchart LR
    Q["Request"] --> H["Harness constructs context"]
    H --> M["Model proposes an action"]
    M --> T["Tool reads records or calculates"]
    T --> V["Checks and visible response"]
    V --> G["Evaluator applies rubric"]
    H -.-> H1["Missing history or insufficient budget"]
    M -.-> M1["Incorrect rate or argument"]
    T -.-> T1["Missing join or incomplete coverage"]
    V -.-> V1["Useful result stopped"]
    G -.-> G1["Incorrect or incomplete key"]
```

## Document trial and proposed financial work

```mermaid
flowchart TD
    D["DeepSeek Harness"] <--> M["Local model via gateway"]
    D <--> K["Read-only document adapter"]
    K --> L["list_knowledge_sources"]
    K --> S["search_knowledge"]
    K --> R["read_knowledge_document"]
    S --> X["Two dense queries and sparse terms"]
    X --> F["Qdrant rank fusion per collection"]
    F --> E["Rerank candidate passages"]
    R --> O["Ordered document chunks"]
    D -.-> P["Proposed financial tools, separate evaluation pending"]
```

The arrows describe the workflow. They do not imply that each transition improved accuracy. The [development history](../docs/02-harness-architectures-and-evolution.md) describes the experiments and their limitations.
