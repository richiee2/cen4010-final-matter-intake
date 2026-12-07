from collections import defaultdict
from services.extraction import REQUIRED_FIELDS


def normalize(value):
    return " ".join(value.casefold().split())


def validate_facts(facts):
    flags = []
    grouped = defaultdict(list)

    for fact in facts:
        grouped[fact["field"]].append(fact)

        if fact["confidence"] < 0.80:
            flags.append({
                "type": "low_confidence",
                "field": fact["field"],
                "message": "Candidate requires additional review.",
                "sources": [fact],
            })

    for field in REQUIRED_FIELDS:
        if field not in grouped:
            flags.append({
                "type": "missing",
                "field": field,
                "message": "Required information is missing.",
                "sources": [],
            })

    for field, candidates in grouped.items():
        values = defaultdict(list)

        for fact in candidates:
            values[normalize(fact["value"])].append(fact)

        for duplicates in values.values():
            if len(duplicates) > 1:
                flags.append({
                    "type": "duplicate",
                    "field": field,
                    "message": "Matching information appears multiple times.",
                    "sources": duplicates,
                })

        if len(values) > 1:
            flags.append({
                "type": "conflict",
                "field": field,
                "message": "Different values require human reconciliation.",
                "sources": candidates,
            })

    return flags
