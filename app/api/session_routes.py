from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.deps import get_db
from app.schemas.session import SessionCreate, SessionResponse
from app.services import session_service
from app.repositories import session_repo

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("/", response_model=SessionResponse)
def create_session(payload: SessionCreate, db: Session = Depends(get_db)):
    try:
        obj = session_service.create_session(
            db,
            payload.session_id,
            payload.user_id,
            payload.manual_id
        )
        return obj
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/{session_id}", response_model=SessionResponse)
def get_session(session_id: str, db: Session = Depends(get_db)):
    obj = session_repo.get_session(db, session_id)
    if not obj:
        raise HTTPException(404, "not found")
    return obj


@router.delete("/{session_id}")
def delete_session(session_id: str, db: Session = Depends(get_db)):
    obj = session_repo.get_session(db, session_id)
    if not obj:
        raise HTTPException(404, "not found")

    session_repo.delete_session(db, obj)
    return {"deleted": True}


@router.post("/{session_id}/close", response_model=SessionResponse)
def close_session(session_id: str, db: Session = Depends(get_db)):
    try:
        return session_service.close_session(db, session_id)
    except ValueError as e:
        raise HTTPException(404, str(e))
