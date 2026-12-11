
import re

HISTORICAL_TERMS = [
    "history of",
    "previously diagnosed with",
    "past medical history of",
    "previous diagnosis of",
]

NEGATION_TERMS = [
    "no",
    "not",
    "denies",
    "without",
    "absent",
    "negative for",
    "ruled out",
]

UNCERTAINTY_TERMS = [
    "possible",
    "possibly",
    "suspected",
    "probable",
    "likely",
    "rule out",
    "r/o",
    "may have",
]


def identify_context(text, entity):
    """
    Identify whether a clinical finding is current,
    historical, negated, uncertain, or resolved.
    """

    start = entity["start"]
    end = entity["end"]

    # Look at words immediately before and after the finding.
    prefix = text[max(0, start - 100):start].lower()
    suffix = text[end:min(len(text), end + 50)].lower()

    # 1. Negation detection
    negation_pattern = (
        r"\b(no|not|denies|without|absent)"
        r"(?:\s+\w+){0,4}\s*$"
    )

    if re.search(negation_pattern, prefix):
        return "negated"

    if "negative for" in prefix[-60:] or "ruled out" in prefix[-60:]:
        return "negated"

    # 2. Uncertainty detection
    uncertainty_pattern = (
        r"\b(possible|possibly|suspected|probable|likely|"
        r"rule out|r/o|may have)\b"
    )

    if re.search(uncertainty_pattern, prefix):
        return "uncertain"

    # 3. Historical condition detection
    if any(term in prefix for term in HISTORICAL_TERMS):
        return "historical"

    # 4. Resolved condition detection
    if re.search(r"\b(resolved|has resolved|no longer present)\b", suffix):
        return "resolved"

    # 5. Default classification
    return "current"
