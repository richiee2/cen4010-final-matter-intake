import uuid
from datetime import datetime, timezone


def compose_report(matter_id, documents, facts, flags):
    approved = []
    unresolved = []
    rejected = []

    for fact in facts:
        if fact["matter_id"] != matter_id:
            raise ValueError("Matter mismatch.")

        entry = {
            "field": fact["field"],
            "value": fact["value"],
            "status": fact["status"],
            "source": fact["filename"],
            "document_id": fact["document_id"],
            "page": fact["page"],
            "excerpt": fact["excerpt"],
            "reviewed_by": fact.get("reviewed_by"),
        }

        if fact["status"] in {"approved", "corrected"}:
            approved.append(entry)
        elif fact["status"] == "rejected":
            rejected.append(entry)
        else:
            unresolved.append(entry)

    return {
        "report_id": str(uuid.uuid4()),
        "matter_id": matter_id,
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "status": "draft",
        "documents": [
            {
                "filename": d["filename"],
                "document_id": d["document_id"],
                "checksum": d["checksum"],
            }
            for d in documents
        ],
        "approved_facts": approved,
        "unresolved_items": unresolved,
        "rejected_facts": rejected,
        "flags": flags,
        "disclaimer": (
            "Synthetic demonstration only. "
            "This report does not provide legal advice "
            "or determine liability."
        ),
    }


def verify_report(report, actor, role):
    if role != "designated_reviewer":
        raise PermissionError(
            "Only a designated reviewer can verify reports."
        )

    if not actor.strip():
        raise ValueError("Reviewer identity required.")

    if report["status"] != "draft":
        raise ValueError("Only draft reports can be verified.")

    if not report["approved_facts"]:
        raise ValueError("No approved facts available.")

    if any(
        f["status"] == "pending"
        for f in report["unresolved_items"]
    ):
        raise ValueError(
            "All pending facts must be reviewed first."
        )

    values = {}

    for fact in report["approved_facts"]:
        field = fact["field"]
        value = " ".join(fact["value"].casefold().split())
        values.setdefault(field, set()).add(value)

    if any(len(v) > 1 for v in values.values()):
        raise ValueError(
            "Conflicting approved values must be reconciled."
        )

    updated = report.copy()
    updated["report_id"] = str(uuid.uuid4())
    updated["previous_report_id"] = report["report_id"]
    updated["status"] = "verified"
    updated["verified_by"] = actor
    updated["verified_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    return updated


def mark_ready(report, actor, role):
    if role != "designated_reviewer":
        raise PermissionError("Unauthorized readiness action.")

    if not actor.strip():
        raise ValueError("Reviewer identity required.")

    if report["status"] != "verified":
        raise ValueError("Report must be verified first.")

    updated = report.copy()
    updated["report_id"] = str(uuid.uuid4())
    updated["previous_report_id"] = report["report_id"]
    updated["status"] = "ready_for_attorney"
    updated["ready_by"] = actor
    updated["ready_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    return updated


def render_report(report):
    lines = [
        "# Matter Intake Report",
        "",
        f"Matter ID: {report['matter_id']}",
        f"Status: {report['status']}",
        f"Created: {report['created_at']}",
        "",
        "## Document Inventory",
    ]

    for doc in report["documents"]:
        lines.append(f"- {doc['filename']}")

    lines.extend(["", "## Approved Facts"])

    for fact in report["approved_facts"]:
        lines.append(
            f"- {fact['field']}: {fact['value']} "
            f"[{fact['source']}, page {fact['page']}]"
        )

    lines.extend(["", "## Unresolved Items"])

    for fact in report["unresolved_items"]:
        lines.append(
            f"- {fact['field']}: {fact['value']} "
            f"({fact['status']}) "
            f"[{fact['source']}, page {fact['page']}]"
        )

    lines.extend(["", "## Exception Flags"])

    for flag in report["flags"]:
        lines.append(
            f"- {flag['type']}: {flag['field']} "
            f"- {flag['message']}"
        )

    lines.extend([
        "",
        "## Review Information",
        f"Verified by: {report.get('verified_by', 'Not verified')}",
        "",
        report["disclaimer"],
    ])

    return "\n".join(lines)
