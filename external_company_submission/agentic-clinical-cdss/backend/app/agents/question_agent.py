"""
E. Question Agent (follow-up question generation)
"""
from app.data_loader import load_homecare_conditions


def generate_followup_questions(final_disease: str, safety_flags: dict, patient_ctx: dict):
    """
    Stage 5. If the diagnosis was flagged as low-specificity, or the
    predicted disease has configured discriminating questions in the
    home-care registry, surface them so the client can re-query with
    richer input instead of forcing a decision on incomplete data.
    """
    questions = []

    homecare = load_homecare_conditions().get("conditions", {})
    # homecare_conditions.json keys are snake_case ids; match by canonical/display name
    match = None
    for _cid, cond in homecare.items():
        if cond.get("canonical_name", "").lower() == final_disease.lower() or cond.get(
            "display_name", ""
        ).lower() == final_disease.lower():
            match = cond
            break

    if match:
        for q in match.get("discriminating_questions", []):
            questions.append(
                {
                    "id": q.get("id"),
                    "text": q.get("text"),
                    "type": q.get("type"),
                    "options": q.get("options"),
                }
            )

    if safety_flags.get("over_specific_diagnosis_flag") and not questions:
        questions.append(
            {
                "id": "q_generic_duration",
                "text": "How long have you had these symptoms, and have they gotten better, worse, or stayed the same?",
                "type": "FREE_TEXT",
                "options": None,
            }
        )

    if not patient_ctx.get("age"):
        questions.append(
            {"id": "q_age", "text": "What is the patient's age?", "type": "FREE_TEXT", "options": None}
        )

    return questions
