from sqlalchemy.orm import Session
from app.models.manual import Manual


def create_manual(db: Session, obj: Manual):
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_manual(db: Session, manual_id: str):
    return db.get(Manual, manual_id)
