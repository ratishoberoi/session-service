from sqlalchemy.orm import Session
from app.models.session import Session as SessionModel


def create_session(db: Session, obj: SessionModel):
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_session(db: Session, session_id: str):
    return db.get(SessionModel, session_id)


def delete_session(db: Session, obj: SessionModel):
    db.delete(obj)
    db.commit()
