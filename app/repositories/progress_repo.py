from sqlalchemy.orm import Session
from app.models.progress_event import ProgressEvent


def event_exists(db: Session, session_id: str, step: int, status: str):
    return db.query(ProgressEvent).filter_by(
        session_id=session_id,
        step_number=step,
        status=status
    ).first()


def create_event(db: Session, session_id: str, step: int, status: str):
    obj = ProgressEvent(
        session_id=session_id,
        step_number=step,
        status=status
    )
    db.add(obj)
