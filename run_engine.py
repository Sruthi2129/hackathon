
import json
import sys
from pathlib import Path

from medical_ai.ner_extractor import extract_entities
from medical_ai.clinical_context import identify_context
from medical_ai.contradiction_detector import detect_contradictions


def process_document(document):
    """
    Process a clinical document through the Medical AI pipeline.

    Steps:
    1. Extract medical findings.
    2. Identify clinical context.
    3. Detect contradictions.
    4. Generate structured output.
    """

    clinical_text = document.get("clinical_text", "")

    if not isinstance(clinical_text, str):
        raise ValueError("clinical_text must be a string")

    # Step 1: Extract medical findings
    entities = extract_entities(clinical_text)

    diagnoses = []

    # Step 2: Identify clinical context
    for entity in entities:

        context = identify_context(clinical_text, entity)

        diagnosis = {
            "documented_text": entity["text"],
            "clinical_context": context,
            "candidate_codes": [],
            "supporting_evidence": [
                {
                    "text": entity["text"],
                    "start": entity["start"],
                    "end": entity["end"]
                }
            ],
            "confidence": None,
            "coding_status": "review_required",
            "validation_issues": [
                "Verified ICD-10-CM reference mapping pending"
            ]
        }

        diagnoses.append(diagnosis)

    # Step 3: Detect contradictions
    contradictions = detect_contradictions(diagnoses)

    # Step 4: Identify documentation gaps
    documentation_gaps = []

    if not diagnoses:
        documentation_gaps.append({
            "issue": "No supported medical terms extracted",
            "recommendation": "Review document and extraction results"
        })

    # Step 5: Identify coding risks
    coding_risks = []

    for diagnosis in diagnoses:

        if diagnosis["clinical_context"] in [
            "uncertain",
            "negated",
            "historical",
            "resolved"
        ]:
            coding_risks.append({
                "finding": diagnosis["documented_text"],
                "risk": "Clinical context requires coder review",
                "severity": "high"
            })

    # Step 6: Generate final structured JSON
    result = {
        "document_id": document.get("document_id", "UNKNOWN"),
        "patient_id": document.get("patient_id", "UNKNOWN"),
        "diagnoses": diagnoses,
        "contradictions": contradictions,
        "documentation_gaps": documentation_gaps,
        "coding_risks": coding_risks,
        "overall_review_status": "pending_coder_review"
    }

    return result


def main():

    if len(sys.argv) != 2:
        print(
            "Usage: py run_engine.py "
            "sample_data/sample_note.json"
        )
        sys.exit(1)

    input_path = Path(sys.argv[1])

    if not input_path.exists():
        print(f"Input file not found: {input_path}")
        sys.exit(1)

    with input_path.open("r", encoding="utf-8") as file:
        document = json.load(file)

    result = process_document(document)

    # Save output
    output_path = Path("shared/sample_output.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=4)

    # Display output
    print(json.dumps(result, indent=4))

    print(f"\nOutput saved to: {output_path}")


if __name__ == "__main__":
    main()
