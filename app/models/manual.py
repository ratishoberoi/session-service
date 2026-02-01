from sqlalchemy import Column, String, Integer, DateTime, JSON
from sqlalchemy.sql import func
from app.db.base import Base


class Manual(Base):
    __tablename__ = "manuals"

    manual_id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    total_steps = Column(Integer, nullable=False)

    extra_data = Column(JSON, nullable=True)   # ← renamed

    created_at = Column(DateTime(timezone=True), server_default=func.now())
