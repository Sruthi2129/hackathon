
import re

MEDICAL_TERMS = [
    "type 2 diabetes",
    "type 1 diabetes",
    "chronic kidney disease",
    "heart failure",
    "high blood pressure",
    "hypertension",
    "diabetes",
    "pneumonia",
    "asthma",
    "chest pain",
    "shortness of breath",
    "fever",
    "cough",
    "anemia",
    "hyperlipidemia",
]


def extract_entities(text):
    """Extract known clinical terms from text."""

    if not isinstance(text, str):
        raise ValueError("Input must be a string.")

    entities = []
    normalized_text = text.lower()

    for term in MEDICAL_TERMS:
        pattern = r"\b" + re.escape(term) + r"\b"

        for match in re.finditer(pattern, normalized_text):
            entities.append({
                "text": text[match.start():match.end()],
                "start": match.start(),
                "end": match.end(),
                "entity_type": "clinical_finding"
            })

    entities.sort(
        key=lambda item: (
            item["start"],
            -(item["end"] - item["start"])
        )
    )

    filtered_entities = []

    for entity in entities:
        overlaps = any(
            entity["start"] < existing["end"]
            and entity["end"] > existing["start"]
            for existing in filtered_entities
        )

        if not overlaps:
            filtered_entities.append(entity)

    return sorted(filtered_entities, key=lambda item: item["start"])
