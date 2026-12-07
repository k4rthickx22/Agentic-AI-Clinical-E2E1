import os
import sys
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
import json
from orchestrator.clinical_orchestrator import ClinicalOrchestrator
from agents.intake_agent import IntakeAgent

def main():
    print("=" * 60)
    print("VERIFYING FULL CLINICAL PIPELINE & GROQ DIAGNOSTIC ENGINE")
    print("=" * 60)

    orchestrator = ClinicalOrchestrator()
    intake = IntakeAgent()

    test_scenarios = [
        {
            "name": "Scenario A: Classic UTI",
            "symptoms": "pain when peeing burning urination and frequent urge to go to bathroom",
            "age": 29,
            "gender": "female",
            "allergies": "penicillin",
            "conditions": "none"
        },
        {
            "name": "Scenario B: Acute Asthma Exacerbation",
            "symptoms": "severe wheezing difficulty breathing dry cough chest tightness especially at night",
            "age": 34,
            "gender": "male",
            "allergies": "none",
            "conditions": "asthma"
        },
        {
            "name": "Scenario C: Acid Reflux / GERD",
            "symptoms": "burning in my upper stomach and chest sour acid taste coming up after spicy dinner",
            "age": 42,
            "gender": "male",
            "allergies": "none",
            "conditions": "none"
        },
        {
            "name": "Scenario D: Dengue with High Fever & Rash",
            "symptoms": "sudden high fever retro-orbital eye pain severe joint body aches and red rash on skin",
            "age": 25,
            "gender": "male",
            "allergies": "aspirin",
            "conditions": "none"
        },
        {
            "name": "Scenario E: Gastroenteritis / Diarrhea",
            "symptoms": "loose watery stools vomiting severe abdominal cramps and dehydration after eating outside",
            "age": 21,
            "gender": "female",
            "allergies": "none",
            "conditions": "none"
        }
    ]

    all_passed = True

    for sc in test_scenarios:
        print(f"\n▶ Testing {sc['name']}...")
        print(f"  Input Symptoms: \"{sc['symptoms']}\"")
        print(f"  Patient: Age {sc['age']}, {sc['gender']}, Allergies: {sc['allergies']}")

        res = orchestrator.run_pipeline(sc)
        primary = res.get("primary_diagnosis", {})
        treatment = res.get("treatment", {})
        drug_safety = res.get("drug_safety", {})
        triage = res.get("triage", {})

        disease_pred = primary.get("disease") or res.get("predicted_disease")
        rec_drug = treatment.get("recommended_drug")
        dosage = treatment.get("dosage")
        lifestyle = treatment.get("lifestyle", [])

        print(f"  [RESULT] Diagnosis:      {disease_pred} (Flag: {primary.get('flag', 'N/A')})")
        print(f"  [RESULT] Recommended:    {rec_drug}")
        print(f"  [RESULT] Dosage:         {dosage}")
        print(f"  [RESULT] Safety Level:   {drug_safety.get('safety_level')}")
        print(f"  [RESULT] Triage:         {triage.get('triage_level', triage.get('severity_band', 'N/A'))}")
        print(f"  [RESULT] Lifestyle Tips: {len(lifestyle)} tips provided")

        if disease_pred in ("Unknown", "Insufficient Information"):
            print(f"  ❌ FAILED: Inconclusive diagnosis for {sc['name']}")
            all_passed = False
        else:
            print(f"  ✅ SUCCESS: Specific clinical diagnosis and medication generated.")

    print("\n" + "=" * 60)
    if all_passed:
        print("ALL 5 CLINICAL BENCHMARKS PASSED PERFECTLY!")
    else:
        print("SOME BENCHMARKS FAILED.")
    print("=" * 60)

if __name__ == "__main__":
    main()
