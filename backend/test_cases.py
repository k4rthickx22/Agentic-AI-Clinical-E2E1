import sys
sys.path.insert(0, '.')
from orchestrator.clinical_orchestrator import ClinicalOrchestrator

o = ClinicalOrchestrator()
cases = [
    ("severe fever cold cough and constant vomiting", 25, "Male"),
    ("I have severe knee pain", 22, "Male"),
    ("morning my eye is paining from morning", 22, "Male"),
    ("I have headache", -122, "Male"),
    ("fever I have severe fever from yesterday morning with constant vomiting", 30, "")
]

for text, age, gender in cases:
    res = o.run_pipeline({"age": age, "gender": gender, "symptoms": text, "allergies": "", "conditions": ""})
    diag = res.get("primary_diagnosis", {})
    d_name = diag.get("disease") if isinstance(diag, dict) else str(diag)
    status = res.get("outcome_status")
    treat = res.get("treatment", {})
    t_status = res.get("treatment_outcome")
    drug = treat.get("recommended_drug") if isinstance(treat, dict) else "N/A"
    dosage = treat.get("dosage") if isinstance(treat, dict) else "N/A"
    print(f"=== Text: {text} | Input Age: {age} ===")
    print(f"  Diag: {d_name}")
    print(f"  Outcome Status: {status}")
    print(f"  Treatment Outcome: {t_status}")
    print(f"  Drug: {drug}")
    print(f"  Dosage: {dosage}\n")
