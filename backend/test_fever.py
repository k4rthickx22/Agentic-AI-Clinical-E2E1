import os
import sys

# Add backend directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from orchestrator.clinical_orchestrator import ClinicalOrchestrator

orchestrator = ClinicalOrchestrator()
patient_data = {
    "name": "Anonymous",
    "age": 22,
    "gender": "male",
    "symptoms": "fever",
    "allergies": "none",
    "conditions": "none",
    "weight": 70
}

result = orchestrator.run_pipeline(patient_data)

# Extract core information to print safely
safe_result = {
    "outcome_status": result.get("outcome_status"),
    "treatment_outcome": result.get("treatment_outcome"),
    "primary_diagnosis": result.get("primary_diagnosis"),
    "differential_diagnoses": [
        {
            "disease": d.get("disease"),
            "probability": d.get("probability"),
            "evidence_score": d.get("evidence_score"),
            "supporting_findings": [sf.get("finding") if isinstance(sf, dict) else str(sf) for sf in d.get("supporting_findings", [])],
            "contradictory_findings": [cf.get("finding") if isinstance(cf, dict) else str(cf) for cf in d.get("contradictory_findings", [])],
            "absent_expected_findings": d.get("absent_expected_findings"),
            "certainty": d.get("certainty")
        } for d in result.get("differential_diagnoses", [])
    ],
    "triage": result.get("triage")
}

import json
print(json.dumps(safe_result, indent=2))
