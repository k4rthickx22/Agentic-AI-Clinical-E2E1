from typing import List, Optional
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import get_db, get_current_user
from app.agents.orchestrator import run_clinical_pipeline
from app.audit import log_action
from app.ml.translator import translate_text
from app.database.models import Consultation, User
from app.schemas import ConsultRequest, ConsultationOut

router = APIRouter(prefix="/consult", tags=["consult"])


def _build_patient_summary_text(result: dict) -> str:
    if result["status"] == "EMERGENCY_ESCALATION":
        return result["message"]
    diag = result["diagnosis"]
    treat = result["treatment"]
    sev = result["severity"]
    drug = treat.get("drug") or {}
    parts = [
        f"Based on your symptoms, the likely condition is {diag['predicted_disease']}.",
        f"Assessed severity: {sev['band']}.",
    ]
    if drug.get("drug_name"):
        parts.append(f"Recommended treatment: {drug['drug_name']}, {treat.get('dosage') or ''}.")
    if treat.get("when_to_seek_care"):
        parts.append(treat["when_to_seek_care"])
    return " ".join(parts)


def _proactive_history_note(db: Session, user_id: int, predicted_disease: Optional[str]) -> Optional[str]:
    """
    Proactive AI Health History Analysis: looks at the authenticated
    user's own past consultations (never another patient's) for a repeat
    pattern -- the same predicted condition recurring within 30 days --
    and surfaces a note rather than silently repeating the same advice.
    """
    if not predicted_disease:
        return None

    cutoff = datetime.utcnow() - timedelta(days=30)
    recent_count = (
        db.query(Consultation)
        .filter(
            Consultation.user_id == user_id,
            Consultation.predicted_disease == predicted_disease,
            Consultation.created_at >= cutoff,
        )
        .count()
    )

    if recent_count >= 2:
        n = recent_count + 1
        suffix = "th" if 11 <= n % 100 <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
        return (
            f"This is your {n}{suffix} consultation for {predicted_disease} in the past 30 days. "
            "Recurring episodes like this are worth discussing with a clinician in person rather than "
            "relying on repeated home-care guidance."
        )
    return None


def _run_and_persist(payload: ConsultRequest, db: Session, user: Optional[User]):
    result = run_clinical_pipeline(
        symptoms=payload.symptoms,
        age=payload.age,
        gender=payload.gender,
        allergies=payload.allergies,
        conditions=payload.conditions,
        current_medications=payload.current_medications,
    )

    predicted_disease = (
        result.get("diagnosis", {}).get("predicted_disease") if result["status"] == "COMPLETED" else None
    )

    if user:
        proactive_note = _proactive_history_note(db, user.id, predicted_disease)
        if proactive_note:
            result["proactive_history_note"] = proactive_note

    record = Consultation(
        user_id=user.id if user else None,
        patient_name=payload.patient_name or (user.name if user else "Anonymous"),
        age=payload.age,
        gender=payload.gender,
        symptoms=payload.symptoms,
        predicted_disease=predicted_disease,
        treatment=result.get("treatment"),
        triage=result.get("triage"),
        drug_safety=result.get("final_safety_check"),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    result["consultation_id"] = record.id

    log_action(
        db,
        "CONSULT",
        {
            "consultation_id": record.id,
            "predicted_disease": predicted_disease,
            "status": result["status"],
            "safety_action": (result.get("final_safety_check") or {}).get("action"),
        },
        user_id=user.id if user else None,
    )
    if result.get("final_safety_check", {}).get("action") == "BLOCKED":
        log_action(
            db,
            "SAFETY_BLOCK",
            {"consultation_id": record.id, "rules": result["final_safety_check"]["triggered_rules"]},
            user_id=user.id if user else None,
        )

    # Multilingual patient-facing summary (EN/TA/HI); clinical JSON stays canonical/English
    lang = payload.lang or "en"
    if lang != "en":
        summary_en = _build_patient_summary_text(result)
        translation = translate_text(summary_en, lang)
        result["localized_summary"] = translation

    return result


@router.post("")
def create_consultation(payload: ConsultRequest, db: Session = Depends(get_db)):
    return _run_and_persist(payload, db, None)


@router.post("/authenticated")
def create_consultation_authenticated(
    payload: ConsultRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return _run_and_persist(payload, db, current_user)


@router.get("/history", response_model=List[ConsultationOut])
def get_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return (
        db.query(Consultation)
        .filter(Consultation.user_id == current_user.id)
        .order_by(Consultation.created_at.desc())
        .all()
    )
