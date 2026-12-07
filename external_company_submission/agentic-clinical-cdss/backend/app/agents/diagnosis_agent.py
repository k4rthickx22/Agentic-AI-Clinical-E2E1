"""
C. Diagnosis Supervisor
D. Safety Agent (over-diagnosis safety filtering)
"""
from app.ml.classifier import disease_classifier
from app.ml.llm_fallback import llm_reason_over_candidates


def supervise_diagnosis(symptom_text: str, age=None, gender=None):
    """
    Stage 3: Diagnosis Supervisor.
    Runs the local classifier; if P_max < 0.35, escalates to the LLaMA
    fallback which must choose from the classifier's own candidate list
    (it cannot invent an out-of-repository disease label).
    """
    prediction = disease_classifier.predict(symptom_text, top_k=3)

    llm_info = None
    final_disease = prediction["top_prediction"]
    source = "ML_CLASSIFIER"

    if prediction["needs_llm_fallback"]:
        candidate_labels = [c[0] for c in prediction["candidates"]]
        llm_info = llm_reason_over_candidates(symptom_text, candidate_labels, age, gender)
        if llm_info["used"] and llm_info["predicted_disease"]:
            final_disease = llm_info["predicted_disease"]
            source = "LLM_FALLBACK"

    return {
        "prediction": prediction,
        "llm_fallback": llm_info,
        "final_disease": final_disease,
        "decision_source": source,
        "retained_alternatives": [c[0] for c in prediction["candidates"] if c[0] != final_disease],
    }


def safety_filter(patient_ctx: dict, diagnosis: dict):
    """
    Stage 4: Safety Agent.
    A symptom description that is very short / generic and common to
    many conditions should not be treated as sufficient evidence for one
    specific disease -- flag it as low-specificity rather than silently
    presenting a single confident-looking label.
    """
    symptom_word_count = len(patient_ctx["symptom_text"].split())
    top_conf = diagnosis["prediction"]["confidence"]

    over_specific = symptom_word_count <= 2 and top_conf < 0.55

    return {
        "over_specific_diagnosis_flag": over_specific,
        "note": (
            "Symptom description is very brief and shared by multiple conditions; "
            "treat this prediction as provisional pending follow-up questions."
            if over_specific
            else "Diagnosis specificity acceptable for downstream stages."
        ),
    }
