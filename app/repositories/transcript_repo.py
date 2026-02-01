from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.transcript import TranscriptMessage


def next_sequence(db: Session, session_id: str) -> int:
    max_seq = db.query(func.max(
        TranscriptMessage.sequence_number
    )).filter_by(session_id=session_id).scalar()

    return (max_seq or 0) + 1


def create_message(db: Session, obj: TranscriptMessage):
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_messages(db: Session, session_id: str):
    return db.query(TranscriptMessage)\
        .filter_by(session_id=session_id)\
        .order_by(TranscriptMessage.sequence_number)\
        .all()
