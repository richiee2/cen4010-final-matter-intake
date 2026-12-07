# Validation and Testing

## Test Environment

- Operating system: macOS
- Python: 3.13.1
- Testing framework: Pytest
- AI runtime: Ollama
- Language model: Qwen2.5 1.5B
- Database: SQLite
- Interface: Streamlit

## Automated Test Results

Date: December 6, 2026

- Total tests: 33
- Passed: 33
- Failed: 0
- Recorded runtime: 0.15 seconds
- Pass rate: 100 percent

The complete terminal results are available in
docs/test_results.txt.

## Baseline Pipeline Tests

The 23 baseline tests cover:

- Document registration and checksums
- Unsupported file rejection
- Empty document rejection
- File size limits
- Candidate fact extraction
- Prevention of automatic approval
- Source references
- Duplicate detection
- Conflict detection
- Missing field detection
- Low-confidence detection
- Human approval and correction
- Human rejection and open review
- Unauthorized review prevention
- Stale fact version detection
- Database persistence
- Pending fact exclusion from approved report facts
- Unauthorized verification prevention
- Premature verification prevention
- Complete workflow execution

## AI Integration Tests

The 10 additional tests cover:

- Valid AI extraction
- Prevention of automatic approval
- Source references
- Hallucinated excerpt rejection
- Unsupported value rejection
- Invalid field rejection
- Invalid schema handling
- Unavailable AI service handling
- Conservative confidence scoring
- Model traceability

These automated tests use mocked AI responses.
They validate application safeguards rather than
general language model accuracy.

## Live Generative AI Evaluation

A separate live test used Qwen2.5 through Ollama
to extract information from an unstructured synthetic
intake document.

| Metric | Rule-Based | Generative AI |
|---|---|---|
| Expected fields | 5 | 5 |
| Extracted expected fields | 0 | 5 |
| Automatically approved facts | 0 | 0 |

The five extracted fields were claimant name,
incident date, incident location, injury description
and contact information.

All five AI candidates remained pending and received
source references.

The same AI extraction workflow was demonstrated
through the Streamlit application.

## Manual Workflow Validation

The structured demonstration produced:

- 3 registered documents
- 11 candidate facts
- 5 initial exception flags
- 11 reviewed facts

The report progressed through the following states:

Draft -> Verified -> Ready for Attorney

The application displayed report revision history
and designated reviewer information.

## Exception Path Validation

Observed and tested exception paths include:

- Conflicting incident dates
- Duplicate candidate facts
- Missing information
- Low-confidence candidates
- Unauthorized review attempts
- Premature report verification
- Invalid AI responses
- Unavailable AI service

## Evaluation Limitations

The automated test runtime does not represent
end-to-end document processing latency.

The live AI evaluation used one synthetic document.
Its results cannot establish general extraction accuracy.

The confidence values are review heuristics rather
than calibrated probabilities.

Production authentication, security testing,
performance benchmarking and stakeholder usability
testing have not been completed.
