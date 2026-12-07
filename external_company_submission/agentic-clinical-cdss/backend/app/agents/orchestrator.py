"""
Clinical Orchestrator -- runs the full 10-stage multi-agent workflow
described in the paper, end to end, for one consultation request.
"""
import time

from app.agents.patient_agent import extract_patient_context, triage_plausibility_check
from app.agents.diagnosis_agent import supervise_diagnosis, safety_filter
from app.agents.question_agent import generate_followup_questions
from app.agents.drug_agent import retrieve_drug_candidates, assess_patient_risk
from app.agents.decision_agent import generate_treatment_decision
from app.agents.severity_agent import assess_severity
from app.agents.contraindication_agent import validate_final_treatment
from app.agents.interaction_agent import check_drug_interactions
from app.emergency import get_emergency_contacts


def run_clinical_pipeline(
    symptoms: str,
    age: int | None = None,
    gender: str | None = None,
    allergies: list[str] | None = None,
    conditions: list[str] | None = None,
    current_medications: list[str] | None = None,
):
    t0 = time.time()

    # Stage 1: Patient and symptom processing
    patient_ctx = extract_patient_context(symptoms, age, gender, allergies, conditions, current_medications)

    # Stage 3 runs before Stage 2's condition-specific check because the
    # triage tree needs a predicted condition to compare red flags against.
    diagnosis = supervise_diagnosis(patient_ctx["symptom_text"], age, gender)

    # Stage 2: Clinical plausibility screening (Triage Tree Agent)
    triage = triage_plausibility_check(patient_ctx, diagnosis["prediction"])
    if triage["action"] == "EMERGENCY_ESCALATION":
        elapsed = round((time.time() - t0) * 1000, 1)
        return {
            "status": "EMERGENCY_ESCALATION",
            "message": (
                "Symptoms described are consistent with a potential medical emergency. "
                "This system cannot provide home-care guidance for this presentation. "
                "Please seek immediate emergency medical evaluation."
            ),
            "reason": triage["reason"],
            "patient_context": patient_ctx,
            "diagnosis": diagnosis,
            "execution_time_ms": elapsed,
            "emergency_contacts": get_emergency_contacts(),
        }

    # Stage 4: Over-diagnosis safety filtering
    safety = safety_filter(patient_ctx, diagnosis)

    # Stage 5: Follow-up question generation
    followup_questions = generate_followup_questions(diagnosis["final_disease"], safety, patient_ctx)

    # Stage 6: Drug candidate retrieval
    drug_candidates = retrieve_drug_candidates(diagnosis["final_disease"])

    # Stage 7: Patient-specific drug-risk assessment
    risk_assessed = assess_patient_risk(
        drug_candidates, patient_ctx["age"], patient_ctx["allergies"], patient_ctx["pre_existing_conditions"]
    )

    # Stage 8: Treatment decision generation
    treatment = generate_treatment_decision(diagnosis["final_disease"], risk_assessed)

    # Stage 9: Severity assessment
    severity = assess_severity(patient_ctx)

    # Stage 10: Final contraindication and interaction validation
    final_safety = validate_final_treatment(
        diagnosis["final_disease"], treatment["chosen_drug"], patient_ctx, severity
    )

    # Interaction Agent: drug-drug interaction check against reported current medications
    interaction_check = check_drug_interactions(
        (final_safety["final_drug"] or {}).get("drug_name", ""), patient_ctx["current_medications"]
    )

    elapsed = round((time.time() - t0) * 1000, 1)

    return {
        "status": "COMPLETED",
        "patient_context": {k: v for k, v in patient_ctx.items() if k != "symptom_text"} | {"symptom_text": patient_ctx["symptom_text"]},
        "diagnosis": {
            "predicted_disease": diagnosis["final_disease"],
            "confidence": diagnosis["prediction"]["confidence"],
            "decision_source": diagnosis["decision_source"],
            "candidates": diagnosis["prediction"]["candidates"],
            "icd10_code": diagnosis["prediction"]["icd10_code"] or treatment.get("icd10_code"),
            "llm_fallback": diagnosis["llm_fallback"],
        },
        "triage": triage,
        "safety_filter": safety,
        "followup_questions": followup_questions,
        "treatment": {
            "drug": (final_safety["final_drug"] or {}),
            "dosage": treatment["dosage"],
            "lifestyle": treatment["lifestyle"],
            "when_to_seek_care": treatment["when_to_seek_care"],
            "guideline_citation": treatment["guideline_citation"],
            "substitution_note": treatment["substitution_note"],
            "eligible_alternatives": [d["drug_name"] for d in treatment["eligible_alternatives"]],
        },
        "severity": severity,
        "final_safety_check": final_safety,
        "drug_interactions": interaction_check,
        "execution_time_ms": elapsed,
        "emergency_contacts": get_emergency_contacts(),
    }
