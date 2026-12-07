import uuid

FACT_FIELDS = {
    "claimant name": "claimant_name",
    "incident date": "incident_date",
    "incident location": "incident_location",
    "injury description": "injury_description",
    "contact information": "contact_information",
}

REQUIRED_FIELDS = list(FACT_FIELDS.values())


def extract_facts(documents):
    facts = []

    for document in documents:
        for page_number, page in enumerate(
            document["pages"], start=1
        ):
            for line in page.splitlines():
                if ":" not in line:
                    continue

                label, value = line.split(":", 1)
                label = label.strip().lower()
                value = value.strip()

                if label not in FACT_FIELDS or not value:
                    continue

                uncertain = (
                    len(value) < 3
                    or "unknown" in value.lower()
                    or "possibly" in value.lower()
                    or "?" in value
                )

                facts.append({
                    "fact_id": str(uuid.uuid4()),
                    "matter_id": document["matter_id"],
                    "field": FACT_FIELDS[label],
                    "value": value,
                    "confidence": 0.50 if uncertain else 0.95,
                    "status": "pending",
                    "document_id": document["document_id"],
                    "filename": document["filename"],
                    "page": page_number,
                    "excerpt": line.strip(),
                    "version": 1,
                    "extraction_mode": "rule_based",
                })

    return facts
