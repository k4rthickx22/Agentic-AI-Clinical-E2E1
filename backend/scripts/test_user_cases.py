import urllib.request
import json

cases = [
    {"name": "Cold test", "symptoms": "I have cold", "age": 22, "gender": "Male"},
    {"name": "Cough and cold test", "symptoms": "I have cough and cold", "age": 22, "gender": "Male"},
    {"name": "Fever alone test", "symptoms": "I have fever", "age": 22, "gender": "Male"},
    {"name": "Severe fever test", "symptoms": "I have severe fever", "age": 22, "gender": "Male"},
    {"name": "Severe fever with vomiting", "symptoms": "I have severe fever with vomiting", "age": 22, "gender": "Male"},
]

for c in cases:
    payload = {
        "name": "Karthick",
        "symptoms": c["symptoms"],
        "age": c["age"],
        "gender": c["gender"],
        "allergies": "none",
        "conditions": "none"
    }
    req = urllib.request.Request(
        "http://127.0.0.1:8000/api/diagnose",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        disease = res.get("primary_diagnosis", {}).get("disease")
        rx_disease = res.get("treatment", {}).get("predicted_disease")
        rx_drug = res.get("treatment", {}).get("recommended_drug")
        conf_score = res.get("confidence_score")
        triage = res.get("triage", {}).get("level")
        diffs = [f"{d['disease']} ({int(float(d.get('probability', 0))*100)}pct)" for d in res.get("differential_diagnoses", [])[:4]]
        print("="*60)
        print(f"CASE: {c['name']} | Input: '{c['symptoms']}'")
        print(f"Diagnosis: {disease} (Rx: {rx_disease})")
        print(f"Drug: {rx_drug}")
        print(f"Confidence Score: {conf_score} | Triage: {triage}")
        print(f"Differentials: {', '.join(diffs)}")
