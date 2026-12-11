
from medical_ai.ner_extractor import extract_entities

sample_text = """
Patient has Type 2 diabetes and hypertension.
Patient also reports chest pain.
"""

results = extract_entities(sample_text)

for item in results:
    print(item)
