from sqlalchemy.orm import Session
from app.models.session import Session as SessionModel
from app.repositories import session_repo
from app.models.manual import Manual
from datetime import datetime


def create_session(db: Session, session_id: str, user_id: str, manual_id: str):

    manual = db.get(Manual, manual_id)
    if not manual:
        raise ValueError("manual not found")

    existing = session_repo.get_session(db, session_id)
    if existing:
        raise ValueError("session already exists")

    obj = SessionModel(
        session_id=session_id,
        user_id=user_id,
        manual_id=manual_id,
        current_step=0
    )

    return session_repo.create_session(db, obj)


def close_session(db: Session, session_id: str):
    
    obj = session_repo.get_session(db, session_id)
    if not obj:
        raise ValueError("session not found")

    if obj.status == "CLOSED":
        return obj

    obj.status = "CLOSED"
    obj.ended_at = datetime.utcnow()

    db.commit()
    db.refresh(obj)

    return obj
