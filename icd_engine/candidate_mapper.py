
import re

from icd_engine.icd_lookup import load_reference_data
from icd_engine.code_validator import validate_code


def normalize_text(text):
    """Normalize text for matching."""
    return re.sub(r"[^a-z0-9 ]", " ", str(text).lower()).strip()


def map_diagnosis_to_candidates(diagnosis, limit=5):
    """
    Match a diagnosis against the primary ICD description only.
    Additional notes and inclusion/exclusion references are excluded.
    """

    query = normalize_text(diagnosis)

    if not query:
        return []

    records = load_reference_data()
    matches = []

    for record in records:
        # Only use the primary description before additional notes.
        primary_description = record["description"].split("|")[0].strip()
        normalized_description = normalize_text(primary_description)

        if query in normalized_description:
            matches.append((record, primary_description))

    # If no phrase match exists, require every query word
    # to appear in the primary description.
    if not matches:
        query_words = query.split()

        for record in records:
            primary_description = record["description"].split("|")[0].strip()
            normalized_description = normalize_text(primary_description)

            if all(
                word in normalized_description.split()
                for word in query_words
            ):
                matches.append((record, primary_description))

    candidates = []
    seen_codes = set()

    for record, primary_description in matches:

        code = record["code"]

        if code in seen_codes:
            continue

        seen_codes.add(code)

        candidates.append({
            "code": code,
            "description": primary_description,
            "reference_fiscal_year": record["reference_fiscal_year"],
            "reference_level": record["level"],
            "validation": validate_code(code),
            "coding_status": "review_required",
            "matching_method": "primary_description_match"
        })

        if len(candidates) >= limit:
            break

    return candidates
