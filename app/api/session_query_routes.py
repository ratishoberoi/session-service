from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.deps import get_db
from app.services import session_query_service
from app.schemas.next_step import NextStepResponse

router = APIRouter(prefix="/sessions", tags=["session-query"])


@router.get("/{session_id}/next-step", response_model=NextStepResponse)
def next_step(session_id: str, db: Session = Depends(get_db)):
    try:
        return session_query_service.get_next_step(db, session_id)
    except ValueError as e:
        raise HTTPException(404, str(e))
