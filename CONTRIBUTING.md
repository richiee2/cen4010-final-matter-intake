# Contribution Guidelines

## Development Workflow

1. Fork the repository.
2. Create a feature branch.
3. Implement and document the proposed change.
4. Add or update automated tests.
5. Run the complete test suite.
6. Submit a pull request describing the changes.

## Quality Requirements

- Preserve the modular service architecture.
- Maintain source traceability for candidate facts.
- Never automatically approve AI-generated information.
- Preserve human review and report verification safeguards.
- Document architectural changes.
- Include tests for normal and exception workflows.

## Privacy Requirements

Use synthetic data only.

Do not commit confidential documents, databases, credentials,
API keys, or personal client information.

## Testing

Run:

python -m pytest -v

All existing tests should pass before submitting changes.
