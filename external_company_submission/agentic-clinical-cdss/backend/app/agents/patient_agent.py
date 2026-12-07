"""
A. Patient Agent and Symptom Extractor
B. Triage Tree Agent (clinical plausibility screening)
"""
import re
from app.data_loader import scope_for_disease
from app.agents.vitals_parser import parse_max_temperature_f

RED_FLAG_KEYWORDS = [
    "thunderclap", "worst headache of life", "chest pain radiating",
    "difficulty breathing", "shortness of breath", "unconscious", "seizure", "stroke",
    "severe bleeding", "coughing blood", "hemoptysis", "blue lips",
    "can't breathe", "cannot breathe", "stiff neck", "focal weakness",
]

# Sustained body temperature at or above this is hyperpyrexia -- a medical
# emergency (risk of seizure/brain injury) regardless of the underlying
# diagnosis, so it is checked as a numeric red flag independent of keywords.
HYPERPYREXIA_THRESHOLD_F = 105.0


def extract_patient_context(symptoms: str, age=None, gender=None, allergies=None, conditions=None, current_medications=None):
    """Stage 1: normalize free-text symptoms + structured patient attributes."""
    text = (symptoms or "").strip().lower()
    text = re.sub(r"\s+", " ", text)

    detected_red_flags = [kw for kw in RED_FLAG_KEYWORDS if kw in text]

    temp_f = parse_max_temperature_f(text)
    if temp_f is not None and temp_f >= HYPERPYREXIA_THRESHOLD_F:
        detected_red_flags.append(f"reported temperature {temp_f:.1f}°F (hyperpyrexia)")

    return {
        "symptom_text": text,
        "age": age,
        "gender": gender,
        "allergies": [a.strip().lower() for a in (allergies or [])],
        "pre_existing_conditions": [c.strip().lower() for c in (conditions or [])],
        "current_medications": [m.strip() for m in (current_medications or []) if m.strip()],
        "detected_red_flags": detected_red_flags,
    }


def triage_plausibility_check(patient_ctx: dict, prediction: dict):
    """
    Stage 2: Triage Tree Agent. Compares the predicted condition's
    configured red flags / required symptoms against what was detected.
    Escalates immediately if a global red flag was present in free text.
    """
    if patient_ctx["detected_red_flags"]:
        return {
            "passed": False,
            "action": "EMERGENCY_ESCALATION",
            "reason": f"Red-flag term(s) detected in symptom description: {patient_ctx['detected_red_flags']}",
        }

    disease = prediction["top_prediction"]
    scope = scope_for_disease(disease)

    if not scope:
        # Unknown to the scope registry -- allow it to continue, downstream
        # safety agent will treat it conservatively.
        return {"passed": True, "action": "CONTINUE", "reason": "No scope entry; proceeding with caution."}

    disease_red_flags = [rf.lower() for rf in scope.get("red_flags", [])]
    hit = [rf for rf in disease_red_flags if rf in patient_ctx["symptom_text"]]
    if hit:
        return {
            "passed": False,
            "action": "EMERGENCY_ESCALATION",
            "reason": f"Condition-specific red flag(s) matched: {hit}",
        }

    return {
        "passed": True,
        "action": "CONTINUE",
        "reason": "No red flags detected for predicted condition.",
        "escalation_level": scope.get("escalation_level", "NONE"),
        "category": scope.get("category"),
    }
