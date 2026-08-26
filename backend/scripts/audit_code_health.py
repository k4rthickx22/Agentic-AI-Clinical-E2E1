import os
import sys
import importlib
import inspect

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

modules_to_check = [
    "agents.clinical_reference",
    "agents.contraindication_agent",
    "agents.decision_agent",
    "agents.diagnosis_agent",
    "agents.diagnosis_supervisor",
    "agents.drug_agent",
    "agents.extended_clinical_module",
    "agents.intake_agent",
    "agents.interaction_agent",
    "agents.patient_agent",
    "agents.question_agent",
    "agents.risk_agent",
    "agents.safety_agent",
    "agents.severity_agent",
    "agents.symptom_extractor",
    "agents.triage_tree_agent",
    "agents.vision_agent",
    "agents.vitals_agent",
    "orchestrator.clinical_orchestrator",
    "api.diagnosis_api",
    "api.auth_api",
    "api.vision_api",
    "api.vitals_api",
    "auth.auth_handler",
    "services.db_service"
]

print("=== AUDITING PYTHON MODULE IMPORTS & ATTRIBUTES ===")
errs = []
for mod_name in modules_to_check:
    try:
        mod = importlib.import_module(mod_name)
        print(f"  [OK] {mod_name}")
    except Exception as e:
        print(f"  [FAIL] {mod_name}: {e}")
        errs.append((mod_name, str(e)))

print(f"\nTotal import issues found: {len(errs)}")
