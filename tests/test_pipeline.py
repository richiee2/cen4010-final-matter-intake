import pytest
from pathlib import Path

from services.ingestion import register_document
from services.extraction import extract_facts
from services.validation import validate_facts
from services.review import review_fact
from services.reporting import (
    compose_report,
    verify_report,
    mark_ready,
)
from services import storage


@pytest.fixture
def documents():
    return [
        register_document(
            p.name, p.read_bytes(), "TEST-001"
        )
        for p in sorted(Path("samples").glob("*.txt"))
    ]


@pytest.fixture
def facts(documents):
    return extract_facts(documents)


def test_document_count(documents):
    assert len(documents) == 3


def test_unique_checksums(documents):
    assert len({d["checksum"] for d in documents}) == 3


def test_unsupported_file():
    with pytest.raises(ValueError):
        register_document("test.exe", b"test", "TEST")


def test_empty_document():
    with pytest.raises(ValueError):
        register_document("empty.txt", b"", "TEST")


def test_file_size_limit():
    with pytest.raises(ValueError):
        register_document(
            "large.txt", b"x" * (5 * 1024 * 1024 + 1), "TEST"
        )


def test_candidate_count(facts):
    assert len(facts) == 11


def test_no_automatic_approval(facts):
    assert all(f["status"] == "pending" for f in facts)


def test_source_references(facts):
    assert all(
        f["document_id"] and f["page"] and f["excerpt"]
        for f in facts
    )


def test_duplicate_detection(facts):
    flags = validate_facts(facts)
    assert sum(f["type"] == "duplicate" for f in flags) == 4


def test_conflict_detection(facts):
    flags = validate_facts(facts)
    conflicts = [f for f in flags if f["type"] == "conflict"]
    assert len(conflicts) == 1
    assert conflicts[0]["field"] == "incident_date"


def test_missing_fields():
    flags = validate_facts([])
    assert len(flags) == 5
    assert all(f["type"] == "missing" for f in flags)


def test_low_confidence():
    doc = register_document(
        "uncertain.txt",
        b"Claimant Name: Unknown",
        "TEST"
    )
    flags = validate_facts(extract_facts([doc]))
    assert any(f["type"] == "low_confidence" for f in flags)


def test_human_approval(facts):
    updated, event = review_fact(
        facts[0], "approve", "Reviewer", "intake_staff"
    )
    assert updated["status"] == "approved"
    assert updated["version"] == 2
    assert event["old_status"] == "pending"


def test_human_correction(facts):
    updated, event = review_fact(
        facts[0], "correct", "Reviewer",
        "intake_staff", correction="Jordan Smith"
    )
    assert updated["value"] == "Jordan Smith"
    assert updated["status"] == "corrected"
    assert event["old_value"] == facts[0]["value"]


def test_human_rejection(facts):
    updated, _ = review_fact(
        facts[0], "reject", "Reviewer", "intake_staff"
    )
    assert updated["status"] == "rejected"


def test_open_review(facts):
    updated, _ = review_fact(
        facts[0], "open", "Reviewer", "intake_staff"
    )
    assert updated["status"] == "open"


def test_unauthorized_review(facts):
    with pytest.raises(PermissionError):
        review_fact(
            facts[0], "approve", "Viewer", "attorney_viewer"
        )


def test_stale_version(facts):
    with pytest.raises(ValueError):
        review_fact(
            facts[0], "approve", "Reviewer",
            "intake_staff", expected_version=99
        )


def test_database_persistence(tmp_path, monkeypatch, documents):
    monkeypatch.setattr(
        storage, "DB_PATH", tmp_path / "test.db"
    )
    storage.initialize_database()
    doc = documents[0]
    storage.save_record("documents", doc["document_id"], doc)
    assert storage.load_records("documents", "TEST-001") == [doc]


def test_pending_facts_excluded(documents, facts):
    report = compose_report(
        "TEST-001", documents, facts, validate_facts(facts)
    )
    assert len(report["approved_facts"]) == 0
    assert len(report["unresolved_items"]) == 11


def test_unauthorized_verification(documents, facts):
    report = compose_report("TEST-001", documents, facts, [])
    with pytest.raises(PermissionError):
        verify_report(report, "Staff", "intake_staff")


def test_premature_verification(documents, facts):
    updated, _ = review_fact(
        facts[0], "approve", "Staff", "intake_staff"
    )
    report = compose_report(
        "TEST-001", documents, [updated] + facts[1:], []
    )
    with pytest.raises(ValueError):
        verify_report(report, "Reviewer", "designated_reviewer")


def test_complete_workflow(documents, facts):
    reviewed = []

    for fact in facts:
        action = "approve"

        if (
            fact["field"] == "incident_date"
            and fact["value"] == "2026-10-16"
        ):
            action = "reject"

        updated, _ = review_fact(
            fact, action, "Staff", "intake_staff"
        )
        reviewed.append(updated)

    report = compose_report(
        "TEST-001", documents, reviewed,
        validate_facts(reviewed)
    )

    assert len(report["approved_facts"]) == 10
    assert len(report["rejected_facts"]) == 1

    verified = verify_report(
        report, "Reviewer", "designated_reviewer"
    )
    assert verified["status"] == "verified"

    ready = mark_ready(
        verified, "Reviewer", "designated_reviewer"
    )
    assert ready["status"] == "ready_for_attorney"
    assert ready["previous_report_id"] == verified["report_id"]
