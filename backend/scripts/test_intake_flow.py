import urllib.request
import json

def test_intake_flow(symptoms, answers_to_submit):
    print("="*60)
    print(f"TESTING INTAKE: '{symptoms}'")
    
    # 1. Start intake session
    start_payload = {
        "name": "Karthick",
        "symptoms": symptoms,
        "age": 22,
        "gender": "Male",
        "allergies": "none",
        "conditions": "none"
    }
    req = urllib.request.Request(
        "http://127.0.0.1:8000/api/intake/start",
        data=json.dumps(start_payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as resp:
        start_res = json.loads(resp.read().decode("utf-8"))
    
    session_id = start_res["session_id"]
    current_q = start_res.get("question")
    print(f"Session started: {session_id}")
    
    # Answer questions
    for qid, ans in answers_to_submit.items():
        if not current_q:
            break
        print(f"Q [{current_q['id']}]: {current_q['text']}")
        print(f" -> Submitting Answer: '{ans}'")
        ans_payload = {
            "session_id": session_id,
            "question_id": current_q["id"],
            "answer": ans
        }
        ans_req = urllib.request.Request(
            "http://127.0.0.1:8000/api/intake/answer",
            data=json.dumps(ans_payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(ans_req) as resp:
            ans_res = json.loads(resp.read().decode("utf-8"))
        current_q = ans_res.get("question")
    
    # 3. Conclude diagnosis
    diag_req = urllib.request.Request(
        "http://127.0.0.1:8000/api/intake/diagnose",
        data=json.dumps({"session_id": session_id}).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(diag_req) as resp:
        diag_res = json.loads(resp.read().decode("utf-8"))
    
    disease = diag_res.get("primary_diagnosis", {}).get("disease")
    drug = diag_res.get("treatment", {}).get("recommended_drug")
    conf = diag_res.get("confidence_score")
    diffs = [f"{d['disease']} ({int(float(d.get('probability', 0))*100)}pct)" for d in diag_res.get("differential_diagnoses", [])[:4]]
    print(f"Final Diagnosis: {disease}")
    print(f"Drug: {drug}")
    print(f"Confidence: {conf}")
    print(f"Differentials: {', '.join(diffs)}")

# Test 1: Fever with burning urination -> UTI
test_intake_flow("I have fever", {
    "fever_severity": "1–3 days with high fever (>102°F)",
    "fever_associated": "Burning urination (urinary infection)"
})

# Test 2: Fever with stomach pain & vomiting -> Gastroenteritis
test_intake_flow("I have fever", {
    "fever_severity": "1–3 days with high fever (>102°F)",
    "fever_associated": "Stomach pain and loose stools (enteric/typhoid)"
})

# Test 3: Fever with cough & runny nose -> Common Cold / Viral Fever
test_intake_flow("I have fever", {
    "fever_severity": "1–3 days with mild fever (<101°F)",
    "fever_associated": "Cough and runny nose (viral/respiratory)"
})
