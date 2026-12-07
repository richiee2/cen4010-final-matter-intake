import uuid
from datetime import datetime, timezone

ALLOWED_ACTIONS = {
    "approve", "correct", "reject", "open"
}

REVIEW_ROLES = {
    "intake_staff",
    "designated_reviewer",
}


def review_fact(
    fact,
    action,
    actor,
    role,
    correction=None,
    expected_version=None,
):
    if role not in REVIEW_ROLES:
        raise PermissionError(
            "Unauthorized review action."
        )

    if action not in ALLOWED_ACTIONS:
        raise ValueError("Invalid review action.")

    if expected_version is not None:
        if expected_version != fact["version"]:
            raise ValueError("Stale fact version.")

    if not actor.strip():
        raise ValueError("Reviewer identity required.")

    updated = fact.copy()

    if action in {"approve", "correct"}:
        if not all(
            fact.get(key)
            for key in (
                "document_id", "page", "excerpt"
            )
        ):
            raise ValueError("Source reference required.")

    if action == "correct":
        if not correction or not correction.strip():
            raise ValueError("Correction is required.")

        updated["value"] = correction.strip()
        updated["status"] = "corrected"

    elif action == "approve":
        updated["status"] = "approved"

    elif action == "reject":
        updated["status"] = "rejected"

    else:
        updated["status"] = "open"

    updated["version"] += 1
    updated["reviewed_by"] = actor

    event = {
        "event_id": str(uuid.uuid4()),
        "matter_id": fact["matter_id"],
        "fact_id": fact["fact_id"],
        "actor": actor,
        "role": role,
        "action": action,
        "old_value": fact["value"],
        "new_value": updated["value"],
        "old_status": fact["status"],
        "new_status": updated["status"],
        "version": updated["version"],
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    return updated, event
