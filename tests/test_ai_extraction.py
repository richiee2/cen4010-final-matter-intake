import json
from unittest.mock import patch, Mock

import pytest
import requests

from services.ingestion import register_document
from services.ai_extraction import extract_ai_facts
from services.validation import validate_facts


@pytest.fixture
def document():
    return register_document(
        "synthetic.txt",
        b"Jordan Miller reported neck pain.",
        "AI-TEST-001"
    )


def candidate():
    return {
        "field": "claimant_name",
        "value": "Jordan Miller",
        "excerpt": "Jordan Miller reported neck pain."
    }


def mock_response(items):
    response = Mock()
    response.json.return_value = {
        "response": json.dumps({"facts": items})
    }
    return response


@patch("services.ai_extraction.requests.post")
def test_ai_valid_extraction(post, document):
    post.return_value = mock_response([candidate()])
    facts = extract_ai_facts([document])
    assert len(facts) == 1
    assert facts[0]["value"] == "Jordan Miller"


@patch("services.ai_extraction.requests.post")
def test_ai_no_automatic_approval(post, document):
    post.return_value = mock_response([candidate()])
    facts = extract_ai_facts([document])
    assert facts[0]["status"] == "pending"


@patch("services.ai_extraction.requests.post")
def test_ai_source_reference(post, document):
    post.return_value = mock_response([candidate()])
    fact = extract_ai_facts([document])[0]
    assert fact["document_id"] == document["document_id"]
    assert fact["page"] == 1
    assert fact["excerpt"] in document["pages"][0]


@patch("services.ai_extraction.requests.post")
def test_ai_hallucinated_excerpt(post, document):
    item = candidate()
    item["excerpt"] = "An invented source sentence."
    post.return_value = mock_response([item])
    assert extract_ai_facts([document]) == []


@patch("services.ai_extraction.requests.post")
def test_ai_unsupported_value(post, document):
    item = candidate()
    item["value"] = "Michael Smith"
    post.return_value = mock_response([item])
    assert extract_ai_facts([document]) == []


@patch("services.ai_extraction.requests.post")
def test_ai_invalid_field(post, document):
    item = candidate()
    item["field"] = "legal_liability"
    post.return_value = mock_response([item])
    assert extract_ai_facts([document]) == []


@patch("services.ai_extraction.requests.post")
def test_ai_invalid_schema(post, document):
    response = Mock()
    response.json.return_value = {
        "response": '{"facts": "invalid"}'
    }
    post.return_value = response

    with pytest.raises(ValueError):
        extract_ai_facts([document])


@patch("services.ai_extraction.requests.post")
def test_ai_service_unavailable(post, document):
    post.side_effect = requests.ConnectionError(
        "Ollama unavailable"
    )

    with pytest.raises(requests.ConnectionError):
        extract_ai_facts([document])


@patch("services.ai_extraction.requests.post")
def test_ai_conservative_confidence(post, document):
    post.return_value = mock_response([candidate()])
    facts = extract_ai_facts([document])
    flags = validate_facts(facts)

    assert facts[0]["confidence"] == 0.70
    assert any(
        flag["type"] == "low_confidence"
        for flag in flags
    )


@patch("services.ai_extraction.requests.post")
def test_ai_model_traceability(post, document):
    post.return_value = mock_response([candidate()])
    fact = extract_ai_facts([document])[0]

    assert fact["model"] == "qwen2.5:1.5b"
    assert fact["extraction_mode"] == "ollama_genai"
