# Requirements Traceability Matrix

## Functional Requirements

| ID | Requirement | Implementation | Status |
|---|---|---|---|
| FR01 | Register a matter | Streamlit matter configuration | Demonstrated |
| FR02 | Register unique documents and metadata | Ingestion and checksum validation | Demonstrated |
| FR03 | Extract pending candidate facts | AI and rule-based extraction | Tested |
| FR04 | Maintain source references | Document ID, filename, page and excerpt | Tested |
| FR05 | Detect four exception categories | Validation service | Tested |
| FR06 | Identify conflicting values and sources | Conflict detection | Tested |
| FR07 | Approve, correct, reject or leave facts open | Human review service | Tested |
| FR08 | Preserve corrections during reprocessing | Duplicate document prevention | Partial |
| FR09 | Separate approved and unresolved facts | Report composition | Tested |
| FR10 | Generate structured intake reports | Reporting service | Demonstrated |
| FR11 | Require designated reviewer verification | Role and review status checks | Tested |
| FR12 | Maintain revision history | SQLite report records | Demonstrated |

## Nonfunctional Requirements

| ID | Requirement | Evidence | Status |
|---|---|---|---|
| NFR01 | Process documents within performance target | Formal benchmark not conducted | Not verified |
| NFR02 | Maintain fact traceability | Source reference tests | Tested |
| NFR03 | Protect confidential information and restrict access | Local inference and simulated roles | Partial |
| NFR04 | Maintain audit history | Actor, timestamp, values and version | Tested |
| NFR05 | Provide readable reports | Manual demonstration | Demonstrated |
| NFR06 | Prevent automatic approval | Baseline and AI safeguard tests | Tested |
| NFR07 | Avoid automated legal recommendations | Restricted schema and deterministic reporting | Implemented |
| NFR08 | Handle failures safely | Invalid input and unavailable AI tests | Tested |
| NFR09 | Validate AI output and provide alternative extraction | Schema checks and manual rule-based mode | Tested |

## Status Definitions

- Tested: Supported by automated test evidence.
- Demonstrated: Observed during manual execution.
- Implemented: Present in the prototype but not independently validated.
- Partial: Some aspects are implemented, but the full requirement is unmet.
- Not verified: Insufficient evidence to establish compliance.

## Scope Limitations

The prototype is intended for synthetic demonstration data.
Production authentication, comprehensive reprocessing,
formal performance benchmarking and stakeholder acceptance
testing remain future work.
