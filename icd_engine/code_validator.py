
import re

from icd_engine.icd_lookup import search_by_code, get_change_history


ICD_CODE_PATTERN = re.compile(
    r"^[A-Z][0-9][A-Z0-9](?:\.[A-Z0-9]{1,4})?$"
)


def validate_code(code):
    """Check code format and presence in the FY2022 reference."""

    normalized_code = str(code).strip().upper()

    result = {
        "code": normalized_code,
        "format_valid": False,
        "found_in_fy2022_reference": False,
        "reference_fiscal_year": "FY2022",
        "change_history": [],
        "validation_status": "review_required",
        "message": ""
    }

    if not ICD_CODE_PATTERN.fullmatch(normalized_code):
        result["message"] = "Code format is not recognized."
        return result

    result["format_valid"] = True

    matches = search_by_code(normalized_code)

    if not matches:
        result["message"] = (
            "Code was not found in the FY2022 hierarchy. "
            "Check the code against an applicable official code set."
        )
        return result

    result["found_in_fy2022_reference"] = True
    result["change_history"] = get_change_history(normalized_code)
    result["message"] = (
        "Code exists in the FY2022 reference. "
        "Current-year validity, billable status, and coding accuracy "
        "still require verification and coder review."
    )

    return result
