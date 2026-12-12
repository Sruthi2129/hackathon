
import json
import sys
from pathlib import Path

from medical_ai.ner_extractor import extract_entities
from medical_ai.clinical_context import identify_context
from medical_ai.contradiction_detector import detect_contradictions

from icd_engine.candidate_mapper import map_diagnosis_to_candidates
from icd_engine.code_validator import validate_code


def process_document(document):

    clinical_text = document.get("clinical_text", "")

    if not isinstance(clinical_text, str):
        raise ValueError("clinical_text must be a string")

    entities = extract_entities(clinical_text)
    diagnoses = []

    for entity in entities:

        context = identify_context(clinical_text, entity)

        # Do not suggest coding candidates for non-current findings.
        if context == "current":
            candidates = map_diagnosis_to_candidates(entity["text"])
        else:
            candidates = []

        validated_candidates = []

        for candidate in candidates:
            validation = validate_code(candidate["code"])

            validated_candidates.append({
                **candidate,
                "reference_validation": validation
            })

        diagnosis = {
            "documented_text": entity["text"],
            "clinical_context": context,
            "candidate_codes": validated_candidates,
            "supporting_evidence": [{
                "text": entity["text"],
                "start": entity["start"],
                "end": entity["end"]
            }],
            "coding_status": "review_required",
            "validation_issues": []
        }

        if context != "current":
            diagnosis["validation_issues"].append(
                "Finding is not documented as current; coding review required."
            )

        if not candidates and context == "current":
            diagnosis["validation_issues"].append(
                "No matching description found in the FY2022 reference."
            )

        diagnoses.append(diagnosis)

    contradictions = detect_contradictions(diagnoses)

    documentation_gaps = []

    if not diagnoses:
        documentation_gaps.append({
            "issue": "No supported medical terms extracted",
            "recommendation": "Review the document and extraction results."
        })

    coding_risks = []

    for diagnosis in diagnoses:
        if diagnosis["clinical_context"] != "current":
            coding_risks.append({
                "finding": diagnosis["documented_text"],
                "risk": "Clinical context requires coder review.",
                "severity": "high"
            })

    return {
        "document_id": document.get("document_id", "UNKNOWN"),
        "patient_id": document.get("patient_id", "UNKNOWN"),
        "reference_dataset": "ICD-10-CM FY2022 hierarchy",
        "reference_limitation": (
            "Prototype reference only. Not a current FY2027 code validation."
        ),
        "diagnoses": diagnoses,
        "contradictions": contradictions,
        "documentation_gaps": documentation_gaps,
        "coding_risks": coding_risks,
        "overall_review_status": "pending_coder_review"
    }


def main():

    if len(sys.argv) != 2:
        print("Usage: py run_engine.py sample_data/sample_note.json")
        sys.exit(1)

    input_path = Path(sys.argv[1])

    if not input_path.exists():
        print(f"Input file not found: {input_path}")
        sys.exit(1)

    with input_path.open("r", encoding="utf-8") as file:
        document = json.load(file)

    result = process_document(document)

    output_path = Path("shared/sample_output.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=4)

    print(json.dumps(result, indent=4))
    print(f"\nOutput saved to: {output_path}")


if __name__ == "__main__":
    main()

