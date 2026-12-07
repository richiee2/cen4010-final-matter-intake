# Matter Intake Intelligence

## Project Information

- Developer: Richie Bowes-Edwards
- University: Florida Atlantic University
- Course: CEN4010 - Principles of Software Engineering
- Instructor: Dr. Fernando Koch
- Project: Final Project
- Date: December 6, 2026

## Project Overview

Matter Intake Intelligence is an AI-assisted document-to-report
pipeline designed to support personal injury law firm intake
workflows.

The application transforms synthetic intake documents into
structured candidate facts, identifies inconsistencies, supports
human review, and produces a reviewable matter intake report.

The system does not provide legal advice, determine liability,
or automatically approve AI-generated information.

## Core Features

- TXT and PDF document ingestion
- SHA-256 document checksums
- Duplicate document detection
- Local generative AI extraction using Qwen2.5
- Alternative rule-based extraction
- Source-linked candidate facts
- Missing information detection
- Duplicate and conflicting fact detection
- Low-confidence exception detection
- Human approval, correction, rejection, and open review
- SQLite persistence
- Audit history and fact versioning
- Report generation and verification
- Report revision history
- Designated reviewer authorization checks

## Solution Architecture

The system adapts the Document Intelligence Agentic AI Pipeline
canonical architecture presented in CEN4010.

The implementation uses a modular monolith with separate services
for ingestion, extraction, validation, storage, human review,
and reporting.

Generative AI is used for candidate fact extraction.
Report composition is deterministic to preserve human-approved
information and reduce unsupported content.

## Technology Stack

- Python 3.13
- Streamlit
- SQLite
- Ollama
- Qwen2.5 1.5B
- PyPDF
- Requests
- Pytest

## Installation

Clone the public repository and enter its directory.

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Generative AI Setup

Install Ollama from:

https://ollama.com/download

Download the local model:

```bash
ollama pull qwen2.5:1.5b
```

Ensure Ollama is running before selecting generative AI mode.

Rule-based mode can operate without Ollama.

## Running the Application

```bash
python -m streamlit run app.py
```

Open the following address in your browser:

http://localhost:8501

## Normal Workflow

1. Enter a matter identifier.
2. Select an extraction mode.
3. Upload synthetic documents.
4. Process the documents.
5. Inspect extracted candidate facts.
6. Examine exception flags.
7. Review each candidate fact.
8. Generate a draft report.
9. Select the designated reviewer role.
10. Verify the report.
11. Mark the report ready for attorney review.

## Exception Workflow

The application identifies missing information, duplicate
facts, conflicting values, and low-confidence candidates.

Reviewers can approve, correct, reject, or leave facts open.

Invalid AI responses and unsupported source excerpts are
rejected. AI service failures are surfaced to the user.
The user may select rule-based extraction as an alternative.

## Demonstration Data

The samples directory contains synthetic documents for
demonstrating the rule-based workflow.

The samples/ai directory contains an unstructured synthetic
document for demonstrating generative AI extraction.

No real client information should be uploaded.

## Automated Testing

Run the complete test suite:

```bash
python -m pytest -v
```

Recorded validation results:

- Total automated tests: 33
- Passed: 33
- Failed: 0
- Recorded runtime: 0.15 seconds

The automated AI tests use mocked model responses to validate
application safeguards.

A separate live Qwen2.5 demonstration successfully extracted
all five expected fields from an unstructured synthetic document.
The rule-based extractor returned zero fields for that example.

## AI Safeguards

- Restricted candidate field schema
- Source excerpt validation
- Candidate value validation
- Mandatory human review
- No automatic approval
- Conservative AI review score
- Model identification and source traceability
- No automated legal recommendations

The AI confidence score is a fixed review heuristic, not a
statistically calibrated probability.

## Current Limitations

- Intended for synthetic demonstration data only.
- Demonstration roles are not authenticated user accounts.
- Scanned PDF documents may require OCR.
- AI extraction accuracy may vary with document complexity.
- Live model evaluation is limited to a small synthetic example.
- Production security and scalability have not been established.
- Rule-based fallback is manually selected.
- Report composition is deterministic rather than generative.
- No formal stakeholder usability study has been completed.

## Documentation

Additional design documentation, architecture diagrams,
requirements traceability, and validation evidence are
maintained in the docs directory.

## License

MIT License.

## Design and Validation Resources

- [Solution Architecture](docs/ARCHITECTURE.md)
- [Sequence Diagram](docs/SEQUENCE_DIAGRAM.md)
- [Activity Diagram](docs/ACTIVITY_DIAGRAM.md)
- [Requirements Traceability](docs/REQUIREMENTS.md)
- [Validation Report](docs/VALIDATION.md)
- [Automated Test Results](docs/test_results.txt)
- [AI Assistance Log](docs/AI_ASSISTANCE_LOG.md)
- [Contribution Guidelines](CONTRIBUTING.md)
