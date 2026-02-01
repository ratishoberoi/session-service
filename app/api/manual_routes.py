from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.deps import get_db
from app.schemas.manual import ManualCreate, ManualResponse
from app.services import manual_service
from app.repositories import manual_repo

router = APIRouter(prefix="/manuals", tags=["manuals"])


@router.post("/", response_model=ManualResponse)
def create_manual(payload: ManualCreate, db: Session = Depends(get_db)):
    try:
        return manual_service.create_manual(db, payload)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/{manual_id}", response_model=ManualResponse)
def get_manual(manual_id: str, db: Session = Depends(get_db)):
    obj = manual_repo.get_manual(db, manual_id)
    if not obj:
        raise HTTPException(404, "not found")
    return obj
