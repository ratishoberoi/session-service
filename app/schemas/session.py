from pydantic import BaseModel
from datetime import datetime


class SessionCreate(BaseModel):
    session_id: str
    user_id: str
    manual_id: str


class SessionResponse(BaseModel):
    session_id: str
    user_id: str
    manual_id: str
    current_step: int
    status: str
    started_at: datetime
    ended_at: datetime | None

    class Config:
        from_attributes = True
