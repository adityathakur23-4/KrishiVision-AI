
import json
from pathlib import Path

# Locate project directories automatically
PROJECT_ROOT = Path(__file__).resolve().parent.parent

CLASS_FILE = PROJECT_ROOT / "dataset_info" / "class_names.json"
OUTPUT_FILE = Path(__file__).resolve().parent / "diseases.json"

# Load the 38 CNN class names
with open(CLASS_FILE, "r", encoding="utf-8") as file:
    class_names = json.load(file)

disease_records = []

for class_name in class_names:

    # Separate crop and disease
    crop, disease = class_name.split("___", 1)

    is_healthy = disease.lower() == "healthy"

    record = {
        "class_name": class_name,
        "crop": crop,
        "disease_name": disease,
        "is_healthy": is_healthy,
        "symptoms": [],
        "causes": [],
        "favourable_conditions": [],
        "prevention": [],
        "treatment": [],
        "severity": "not_assessed",
        "source_urls": [],
        "verification_status": "needs_research"
    }

    disease_records.append(record)

# Save all disease records
knowledge_base = {
    "project": "KrishiVision AI",
    "version": "1.0",
    "total_classes": len(disease_records),
    "diseases": disease_records
}

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(knowledge_base, file, indent=4, ensure_ascii=False)

print("Knowledge base generated successfully!")
print("Total classes:", len(disease_records))
print("Healthy classes:", sum(r["is_healthy"] for r in disease_records))
print("Disease classes:", sum(not r["is_healthy"] for r in disease_records))
print("Saved at:", OUTPUT_FILE)
