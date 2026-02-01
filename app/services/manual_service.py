from sqlalchemy.orm import Session
from app.models.manual import Manual
from app.repositories import manual_repo


def create_manual(db: Session, data):
    existing = manual_repo.get_manual(db, data.manual_id)
    if existing:
        raise ValueError("manual exists")

    obj = Manual(**data.dict())
    return manual_repo.create_manual(db, obj)
