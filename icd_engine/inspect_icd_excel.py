
from pathlib import Path
from openpyxl import load_workbook


# Locate the ICD reference folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent
REFERENCE_FOLDER = PROJECT_ROOT / "icd_engine" / "reference_data"


def inspect_icd_excel():

    excel_files = (
        list(REFERENCE_FOLDER.glob("*.xlsx"))
        + list(REFERENCE_FOLDER.glob("*.xlsm"))
    )

    if not excel_files:
        print("ERROR: No Excel workbook found.")
        print(f"Expected location: {REFERENCE_FOLDER}")
        return

    for file_path in excel_files:

        print("\n" + "=" * 70)
        print(f"WORKBOOK: {file_path.name}")
        print("=" * 70)

        try:
            workbook = load_workbook(
                file_path,
                read_only=True,
                data_only=True
            )

            for sheet in workbook.worksheets:

                print("\n" + "-" * 70)
                print(f"SHEET NAME: {sheet.title}")
                print(f"TOTAL ROWS: {sheet.max_row}")
                print(f"TOTAL COLUMNS: {sheet.max_column}")
                print("-" * 70)

                print("\nCOLUMN HEADERS:")

                headers = next(
                    sheet.iter_rows(
                        min_row=1,
                        max_row=1,
                        values_only=True
                    ),
                    ()
                )

                for index, header in enumerate(headers, start=1):
                    print(f"{index}. {header}")

                print("\nFIRST 5 DATA ROWS:")

                for row in sheet.iter_rows(
                    min_row=2,
                    max_row=min(6, sheet.max_row),
                    values_only=True
                ):
                    print(row)

            workbook.close()

        except Exception as error:
            print(f"Could not read {file_path.name}: {error}")


if __name__ == "__main__":
    inspect_icd_excel()
