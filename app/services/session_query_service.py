from sqlalchemy.orm import Session
from app.models.session import Session as SessionModel
from app.models.manual import Manual


def get_next_step(db: Session, session_id: str):

    session = db.get(SessionModel, session_id)
    if not session:
        raise ValueError("session not found")

    manual = db.get(Manual, session.manual_id)

    if session.current_step >= manual.total_steps:
        return {
            "session_id": session.session_id,
            "current_step": session.current_step,
            "next_step": None,
            "completed": True
        }

    return {
        "session_id": session.session_id,
        "current_step": session.current_step,
        "next_step": session.current_step + 1,
        "completed": False
    }
