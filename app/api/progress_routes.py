from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.deps import get_db
from app.schemas.progress import ProgressUpdate
from app.services import progress_service
from app.schemas.session import SessionResponse
from fastapi import BackgroundTasks

router = APIRouter(prefix="/progress", tags=["progress"])


@router.post("/", response_model=SessionResponse)
def update_progress(
    payload: ProgressUpdate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    try:
        return progress_service.handle_progress(
            db,
            payload,
            background_tasks
        )
    except ValueError as e:
        raise HTTPException(400, str(e))
