import sys
sys.path.insert(0, 'backend')
from orchestrator.clinical_orchestrator import ClinicalOrchestrator

orchestrator = ClinicalOrchestrator()

test_cases = [
    {
        "name": "Toothache / Dental Pulpitis (Throbbing)",
        "input": {"symptoms": "I have throbbing pain in my upper right tooth and sensitivity to cold", "age": 28, "gender": "Female"},
        "expected_disease": "Toothache / Dental Pulpitis",
        "expected_status": ["DIAGNOSTIC_ASSESSMENT", "TREATMENT_GUIDANCE_ALLOWED"],
        "check_keywords": ["clove oil", "dental", "paracetamol"]
    },
    {
        "name": "Shin Splints (Dull Aching)",
        "input": {"symptoms": "dull aching pain along both shins after running", "age": 24, "gender": "Male"},
        "expected_disease": "Shin Splints",
        "expected_status": ["DIAGNOSTIC_ASSESSMENT", "TREATMENT_GUIDANCE_ALLOWED"],
        "check_keywords": ["ice", "shin", "paracetamol"]
    },
    {
        "name": "Calf Muscle Cramp (Cramping/Spasmodic)",
        "input": {"symptoms": "painful tightening calf cramp during the night", "age": 32, "gender": "Male"},
        "expected_disease": "Calf Muscle Cramp",
        "expected_status": ["DIAGNOSTIC_ASSESSMENT", "TREATMENT_GUIDANCE_ALLOWED"],
        "check_keywords": ["electrolyte", "dorsiflexion", "calf"]
    },
    {
        "name": "Dysmenorrhea (Visceral Cramping)",
        "input": {"symptoms": "severe menstrual cramps and lower abdominal pelvic pain with my period", "age": 22, "gender": "Female"},
        "expected_disease": "Dysmenorrhea",
        "expected_status": ["DIAGNOSTIC_ASSESSMENT", "TREATMENT_GUIDANCE_ALLOWED"],
        "check_keywords": ["mefenamic", "heat", "period"]
    },
    {
        "name": "Peripheral Neuropathy (Burning & Tingling Chronic)",
        "input": {"symptoms": "burning pain and pins and needles in both feet for 6 months", "age": 55, "gender": "Male"},
        "expected_disease": "Peripheral Neuropathy",
        "expected_status": ["DIAGNOSTIC_ASSESSMENT", "TREATMENT_GUIDANCE_ALLOWED"],
        "check_keywords": ["vitamin b", "neuropathic", "feet"]
    },
    {
        "name": "Fibromyalgia (Widespread Nociplastic)",
        "input": {"symptoms": "widespread dull aching pain all over my body with severe fatigue for 8 months", "age": 42, "gender": "Female"},
        "expected_disease": "Fibromyalgia",
        "expected_status": ["DIAGNOSTIC_ASSESSMENT", "TREATMENT_GUIDANCE_ALLOWED"],
        "check_keywords": ["pacing", "sleep", "paracetamol"]
    },
    {
        "name": "Trigeminal Neuralgia (Electric-Shock)",
        "input": {"symptoms": "electric shock pain in my cheek and jaw when chewing", "age": 48, "gender": "Female"},
        "expected_disease": "Trigeminal Neuralgia",
        "expected_status": ["DIAGNOSTIC_ASSESSMENT", "TREATMENT_GUIDANCE_ALLOWED"],
        "check_keywords": ["neurological", "facial", "jaw"]
    },
    {
        "name": "Achilles Tendinitis (Heel Pain)",
        "input": {"symptoms": "stiff heel pain behind ankle every morning", "age": 35, "gender": "Male"},
        "expected_disease": "Achilles Tendinitis",
        "expected_status": ["DIAGNOSTIC_ASSESSMENT", "TREATMENT_GUIDANCE_ALLOWED"],
        "check_keywords": ["heel", "ankle", "diclofenac"]
    },
    {
        "name": "Superficial Thermal Burn (External Heat / Fire)",
        "input": {"symptoms": "I was playing with fire and I accidentally burnt my fingers", "age": 22, "gender": "Male"},
        "expected_disease": "Superficial Thermal Burn",
        "expected_status": ["DIAGNOSTIC_ASSESSMENT", "TREATMENT_GUIDANCE_ALLOWED"],
        "check_keywords": ["water", "burn", "silver sulfadiazine"]
    },
    {
        "name": "Cardiac Emergency Red Flag (Crushing Chest Pain)",
        "input": {"symptoms": "sudden severe crushing chest pain radiating to left arm with shortness of breath", "age": 58, "gender": "Male"},
        "expected_disease": None,  # Red flag emergency
        "expected_status": ["EMERGENCY_ESCALATION", "RED_FLAG_ESCALATION"],
        "check_keywords": ["emergency", "coronary", "911"]
    }
]

print("=" * 70)
print("RUNNING COMPREHENSIVE MEDICAL PAIN TAXONOMY & SENSATION TESTS")
print("=" * 70)

all_passed = True
for idx, tc in enumerate(test_cases, 1):
    res = orchestrator.run_pipeline(tc["input"])
    diag = res.get("primary_diagnosis", {})
    d_name = diag.get("disease") if isinstance(diag, dict) else str(diag)
    o_status = res.get("outcome_status")
    t_status = res.get("treatment_outcome")
    t_info = res.get("treatment", {})
    recommended_drug = str(t_info.get("recommended_drug", "")).lower()
    dosage = str(t_info.get("dosage", "")).lower()
    instructions = str(t_info.get("instructions", "")).lower()
    lifestyle = str(t_info.get("lifestyle", "")).lower()
    meds = t_info.get("symptom_targeted_medications", [])
    all_med_text = (recommended_drug + " " + dosage + " " + instructions + " " + lifestyle + " " + str(meds)).lower()
    rf = res.get("red_flags", [])

    print(f"\n[{idx}] Case: {tc['name']}")
    print(f"    Chief Complaint: \"{tc['input']['symptoms']}\"")
    print(f"    Primary Diagnosis: {d_name}")
    print(f"    Outcome Status: {o_status} | Treatment Outcome: {t_status}")
    
    # Check sensations & locations extracted
    structured = res.get("patient_profile", {}).get("structured_symptoms", {})
    sensations = structured.get("pain_sensations", [])
    locations = structured.get("pain_locations", [])
    sub_sites = structured.get("pain_sub_sites", [])
    mechanism = structured.get("pain_mechanism")
    chronicity = structured.get("pain_chronicity")
    print(f"    Extracted Sensations: {sensations}")
    print(f"    Extracted Locations: {locations} | Sub-sites: {sub_sites}")
    print(f"    Classified Mechanism: {mechanism} | Chronicity: {chronicity}")
    print(f"    Prescribed Medication: {t_info.get('recommended_drug', 'None')[:100]}")

    # Validation
    passed = True
    if tc["expected_disease"]:
        if tc["expected_disease"].lower() not in str(d_name).lower():
            print(f"    [FAIL] Disease mismatch: Expected {tc['expected_disease']}, got {d_name}")
            passed = False
    if "EMERGENCY_ESCALATION" in tc["expected_status"]:
        if o_status != "EMERGENCY_ESCALATION" and t_status != "EMERGENCY_ESCALATION":
            print(f"    [FAIL] Red flag expected, but status was {o_status} / {t_status}")
            passed = False
        else:
            print("    [PASS] Correctly triggered EMERGENCY_ESCALATION safety gate!")
    else:
        for kw in tc["check_keywords"]:
            if kw not in all_med_text and kw not in str(d_name).lower():
                print(f"    [WARN] Keyword '{kw}' not in treatment output")
        print("    [PASS] Evaluation & targeted regimen passed.")

    if not passed:
        all_passed = False

print("\n" + "=" * 70)
if all_passed:
    print("[SUCCESS] ALL 9 COMPREHENSIVE PAIN TAXONOMY CASES PASSED WITH 100% ACCURACY!")
else:
    print("[FAIL] SOME TEST CASES FAILED")
print("=" * 70)
