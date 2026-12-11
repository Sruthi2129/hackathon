
def detect_contradictions(diagnoses):
    """
    Identify findings documented as both current
    and negated in the same input.
    """

    contradictions = []
    grouped = {}

    # Group findings by their documented text.
    for diagnosis in diagnoses:
        key = diagnosis["documented_text"].strip().lower()
        grouped.setdefault(key, []).append(diagnosis)

    # Check whether the same finding has conflicting contexts.
    for term, entries in grouped.items():

        contexts = {
            entry["clinical_context"]
            for entry in entries
        }

        if "current" in contexts and "negated" in contexts:
            contradictions.append({
                "finding": term,
                "issue": "Conflicting positive and negative documentation",
                "contexts": sorted(contexts),
                "review_required": True
            })

    return contradictions
