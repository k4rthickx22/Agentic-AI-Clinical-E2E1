from collections import Counter

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.auth import get_db, require_clinical_staff
from app.database.models import Consultation, AuditLog, User

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary")
def analytics_summary(db: Session = Depends(get_db), _staff: User = Depends(require_clinical_staff)):
    total = db.query(func.count(Consultation.id)).scalar() or 0

    top_diseases = (
        db.query(Consultation.predicted_disease, func.count(Consultation.id).label("n"))
        .filter(Consultation.predicted_disease.isnot(None))
        .group_by(Consultation.predicted_disease)
        .order_by(func.count(Consultation.id).desc())
        .limit(10)
        .all()
    )

    avg_age = db.query(func.avg(Consultation.age)).scalar()

    # Safety block rate from stored drug_safety JSON
    all_consults = db.query(Consultation.drug_safety).all()
    actions = Counter()
    for (drug_safety,) in all_consults:
        if drug_safety and isinstance(drug_safety, dict):
            actions[drug_safety.get("action", "UNKNOWN")] += 1

    total_chatbot_queries = (
        db.query(func.count(AuditLog.id)).filter(AuditLog.action == "CHATBOT_QUERY").scalar() or 0
    )

    return {
        "total_consultations": total,
        "average_patient_age": round(avg_age, 1) if avg_age else None,
        "top_predicted_diseases": [{"disease": d, "count": n} for d, n in top_diseases],
        "safety_action_breakdown": dict(actions),
        "total_chatbot_queries": total_chatbot_queries,
    }


@router.get("/audit-log")
def get_audit_log(limit: int = 100, db: Session = Depends(get_db), _staff: User = Depends(require_clinical_staff)):
    rows = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()
    return [
        {"id": r.id, "action": r.action, "detail": r.detail, "created_at": r.created_at, "user_id": r.user_id}
        for r in rows
    ]
