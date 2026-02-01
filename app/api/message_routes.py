from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.deps import get_db
from app.schemas.message import MessageCreate, MessageResponse
from app.services import message_service

router = APIRouter(prefix="/messages", tags=["messages"])


@router.post("/", response_model=MessageResponse)
def add_message(payload: MessageCreate, db: Session = Depends(get_db)):
    try:
        return message_service.add_message(db, payload)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/{session_id}", response_model=list[MessageResponse])
def list_messages(session_id: str, db: Session = Depends(get_db)):
    return message_service.list_messages(db, session_id)
