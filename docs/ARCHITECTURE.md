# Solution Architecture

## Canonical Architecture

The project adapts the Document Intelligence Agentic AI
Pipeline canonical architecture presented in CEN4010.

```mermaid
flowchart TD
    A[Source Documents] --> B[Document Ingestion]
    B --> C[(Document Store)]
    C --> D[Generative AI Extraction Service]
    C --> E[Rule-Based Extraction Service]
    D --> F[Validation Service]
    E --> F
    F --> G[(Knowledge and Fact Store)]
    G --> H[Human Review Workbench]
    H -->|Reviewed facts and corrections| G
    G --> I[Report Composition Service]
    I --> J[Reviewable Matter Report]
    J --> K[Designated Reviewer]
    K -->|Corrections required| H
    K -->|Verified and ready| L[Attorney]
    H --> M[(Audit History)]
    K --> M
```

## Architectural Style

The prototype implements a modular monolith with a
locally hosted generative AI model.

Streamlit provides the presentation layer. Python
services implement the application and business logic.
SQLite provides persistent storage.

Ollama hosts the Qwen2.5 1.5B language model locally.

## Component Responsibilities

| Component | Responsibility |
|---|---|
| Streamlit | User interface and workflow coordination |
| Ingestion | File validation, text extraction and checksums |
| AI extraction | Candidate fact extraction from unstructured text |
| Rule-based extraction | Alternative deterministic extraction |
| Validation | Missing, duplicate, conflicting and uncertain facts |
| Storage | Persistent document, fact, report and audit records |
| Human review | Approval, correction, rejection and open review |
| Reporting | Report composition, verification and revision history |

## Architectural Decisions

- Local AI inference reduces external document transmission.
- Human review is mandatory before facts become approved.
- SQLite simplifies local deployment and reproducibility.
- Source references support traceability.
- Deterministic reporting reduces unsupported generated content.
- Modular services support independent testing.

## Deviations from the Canonical Architecture

The canonical report generation component is implemented
as a deterministic report composition service rather than
a second generative AI service.

Document storage and fact storage are logically separated
within the local SQLite persistence layer.

The prototype uses Streamlit rather than a separate REST API.

User roles are simulated and are not authenticated accounts.

The attorney retains final decision-making authority.
