from sqlalchemy.orm import Session
from app.database.models import AuditLog


def log_action(db: Session, action: str, detail: dict | None = None, user_id: int | None = None):
    entry = AuditLog(user_id=user_id, action=action, detail=detail or {})
    db.add(entry)
    db.commit()
