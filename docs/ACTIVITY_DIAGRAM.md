# UML Activity Diagram

```mermaid
flowchart TD
    S((Start)) --> A[Configure matter]
    A --> B[Select extraction mode]
    B --> C[Upload documents]
    C --> D{Valid and unique document?}
    D -->|No| E[Display validation error]
    E --> C
    D -->|Yes| F[Extract candidate facts]
    F --> G{Extraction successful?}
    G -->|No| H[Display error]
    H --> B
    G -->|Yes| I[Store pending facts]
    I --> J[Detect exception flags]
    J --> K[Human review]
    K --> L{Review decision}
    L -->|Approve| M[Approve fact]
    L -->|Correct| N[Correct fact]
    L -->|Reject| O[Reject fact]
    L -->|Leave open| P[Record unresolved fact]
    M --> Q[Save audit event]
    N --> Q
    O --> Q
    P --> Q
    Q --> R{More pending facts?}
    R -->|Yes| K
    R -->|No| T[Generate draft report]
    T --> U{Authorized reviewer and verification permitted?}
    U -->|No| V[Block verification]
    V --> W[Resolve review or role issue]
    W --> U
    U -->|Yes| X[Verify report]
    X --> Y[Mark ready for attorney]
    Y --> Z[Attorney reviews report]
    Z --> END((End))
```

The activity diagram describes the operational workflow,
decision points, exception handling and mandatory human
review requirements.
