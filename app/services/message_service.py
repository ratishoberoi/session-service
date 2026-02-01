from sqlalchemy.orm import Session
from app.models.transcript import TranscriptMessage
from app.models.session import Session as SessionModel
from app.repositories import transcript_repo


def add_message(db: Session, data):

    session = db.get(SessionModel, data.session_id)

    if not session:
        raise ValueError("session not found")

    if session.status != "ACTIVE":
        raise ValueError("session closed")

    seq = transcript_repo.next_sequence(db, data.session_id)

    obj = TranscriptMessage(
        session_id=data.session_id,
        sender=data.sender,
        message=data.message,
        sequence_number=seq
    )

    return transcript_repo.create_message(db, obj)


def list_messages(db: Session, session_id: str):
    return transcript_repo.get_messages(db, session_id)
