
from medical_ai.ner_extractor import extract_entities
from medical_ai.clinical_context import identify_context

sample_text = """
Patient has Type 2 diabetes.
Patient denies chest pain.
History of asthma is documented.
Possible pneumonia is suspected.
"""

entities = extract_entities(sample_text)

for entity in entities:
    context = identify_context(sample_text, entity)

    print(
        f"Finding: {entity['text']} | "
        f"Context: {context}"
    )
