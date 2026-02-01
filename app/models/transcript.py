from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base


class TranscriptMessage(Base):
    __tablename__ = "transcripts"

    id = Column(Integer, primary_key=True, autoincrement=True)

    session_id = Column(
        String,
        ForeignKey("sessions.session_id"),
        index=True
    )

    sender = Column(String, nullable=False)
    message = Column(String, nullable=False)

    sequence_number = Column(Integer, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    session = relationship("Session", back_populates="transcripts")
