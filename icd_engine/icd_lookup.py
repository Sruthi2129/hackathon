
from pathlib import Path
from functools import lru_cache
from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parent.parent
WORKBOOK_PATH = ROOT / "icd_engine" / "reference_data" / "ICD10CM.xlsx"
HIERARCHY_SHEET = "Base_Hierarchy_FY2022"
CHANGE_SHEET = "Code_Level_Documented_Changes"


@lru_cache(maxsize=1)
def load_reference_data():
    """Load the FY2022 ICD-10-CM hierarchy from the Excel workbook."""

    if not WORKBOOK_PATH.exists():
        raise FileNotFoundError(
            f"ICD reference workbook not found: {WORKBOOK_PATH}"
        )

    workbook = load_workbook(
        WORKBOOK_PATH,
        read_only=True,
        data_only=True
    )

    if HIERARCHY_SHEET not in workbook.sheetnames:
        workbook.close()
        raise ValueError(f"Missing worksheet: {HIERARCHY_SHEET}")

    sheet = workbook[HIERARCHY_SHEET]
    headers = [cell.value for cell in next(sheet.iter_rows(min_row=1, max_row=1))]

    code_index = headers.index("Code")
    description_index = headers.index("Description")
    level_index = headers.index("Level")

    records = []

    for row in sheet.iter_rows(min_row=2, values_only=True):
        code = row[code_index]
        description = row[description_index]
        level = row[level_index]

        if not code or not description:
            continue

        code = str(code).strip()
        description = str(description).strip()

        # Ignore chapter headings and non-code rows.
        if not code[0].isalpha():
            continue

        records.append({
            "code": code,
            "description": description,
            "level": str(level or "").strip(),
            "reference_fiscal_year": "FY2022"
        })

    workbook.close()
    return records


def search_by_code(code):
    """Find an exact code in the FY2022 hierarchy."""

    normalized_code = str(code).strip().upper()

    return [
        record
        for record in load_reference_data()
        if record["code"].upper() == normalized_code
    ]


def search_by_description(keyword, limit=10):
    """Find descriptions containing the supplied keyword."""

    keyword = str(keyword).strip().lower()

    if not keyword:
        return []

    matches = [
        record
        for record in load_reference_data()
        if keyword in record["description"].lower()
    ]

    return matches[:limit]


def get_change_history(code):
    """Find documented fiscal-year changes for a code."""

    workbook = load_workbook(
        WORKBOOK_PATH,
        read_only=True,
        data_only=True
    )

    if CHANGE_SHEET not in workbook.sheetnames:
        workbook.close()
        return []

    sheet = workbook[CHANGE_SHEET]
    headers = [cell.value for cell in next(sheet.iter_rows(min_row=1, max_row=1))]
    indexes = {name: headers.index(name) for name in headers if name}

    results = []

    for row in sheet.iter_rows(min_row=2, values_only=True):
        row_code = row[indexes["Code"]]

        if str(row_code).strip().upper() == str(code).strip().upper():
            results.append({
                "fiscal_year": row[indexes["FY"]],
                "change_type": row[indexes["Change Type"]],
                "code": row[indexes["Code"]],
                "description": row[indexes["Description"]],
                "source": row[indexes["Source"]]
            })

    workbook.close()
    return results
