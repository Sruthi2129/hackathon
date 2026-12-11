
from medical_ai.ner_extractor import extract_entities
from medical_ai.clinical_context import identify_context
from medical_ai.contradiction_detector import detect_contradictions

sample_text = """
Patient reports chest pain.
Patient denies chest pain.
Patient has Type 2 diabetes.
"""

entities = extract_entities(sample_text)

diagnoses = []

for entity in entities:
    context = identify_context(sample_text, entity)

    diagnoses.append({
        "documented_text": entity["text"],
        "clinical_context": context
    })

results = detect_contradictions(diagnoses)

print("Detected contradictions:")
print(results)
