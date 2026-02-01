from pydantic import BaseModel
from datetime import datetime


class MessageCreate(BaseModel):
    session_id: str
    sender: str
    message: str


class MessageResponse(BaseModel):
    id: int
    session_id: str
    sender: str
    message: str
    sequence_number: int
    created_at: datetime

    class Config:
        from_attributes = True
