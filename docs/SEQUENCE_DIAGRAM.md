# UML Sequence Diagram

```mermaid
sequenceDiagram
    actor Staff as Intake Staff
    participant UI as Streamlit
    participant I as Ingestion Service
    participant AI as Extraction Service
    participant V as Validation Service
    participant DB as SQLite
    participant R as Review Service
    participant P as Report Service
    actor Reviewer as Designated Reviewer
    actor Attorney

    Staff->>UI: Upload synthetic documents
    UI->>I: Register and validate documents

    alt Invalid or duplicate document
        I-->>UI: Validation error or duplicate warning
        UI-->>Staff: Display exception
    else Valid document
        I-->>UI: Registered document
        UI->>AI: Extract candidate facts

        alt AI unavailable or invalid response
            AI-->>UI: Extraction error
            UI-->>Staff: Display error and fallback option
        else Extraction successful
            AI-->>UI: Pending source-linked facts
            UI->>DB: Store documents and facts
            UI->>V: Validate candidate facts
            V-->>UI: Exception flags
            UI-->>Staff: Display facts and flags
        end
    end

    loop Human review of candidates
        Staff->>UI: Approve, correct, reject or leave open
        UI->>R: Submit review decision
        R-->>UI: Updated fact and audit event
        UI->>DB: Persist review and audit event
    end

    Staff->>UI: Generate draft report
    UI->>P: Compose report
    P-->>UI: Draft report
    UI->>DB: Save report revision

    Reviewer->>UI: Verify report
    UI->>P: Check role and review status

    alt Unauthorized or pending facts
        P-->>UI: Verification blocked
    else Verification permitted
        P-->>UI: Verified report
        Reviewer->>UI: Mark ready for attorney
        UI->>P: Update report status
        P-->>UI: Ready for attorney
        UI->>DB: Save report revision
        Attorney->>UI: Inspect completed report
        UI-->>Attorney: Reviewable work product
    end
```

The sequence diagram represents the normal workflow and
exception paths, including invalid documents, AI failures,
human review and premature report verification.
