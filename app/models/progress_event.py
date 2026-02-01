from sqlalchemy import Column, String, Integer, DateTime
from sqlalchemy.sql import func
from app.db.base import Base


class ProgressEvent(Base):
    __tablename__ = "progress_events"

    id = Column(Integer, primary_key=True)
    session_id = Column(String, index=True)
    step_number = Column(Integer)
    status = Column(String)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
