"""
Resume Model

SQLAlchemy model for resume storage and processing tracking.
"""

from sqlalchemy import Column, Integer, String, Text, JSON, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base


class Resume(Base):
    """Resume model for storing uploaded resumes and parsed data."""

    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)

    # Extracted data
    extracted_text = Column(Text, nullable=True)
    parsed_data = Column(JSON, nullable=True)  # Structured resume data

    # Metadata
    status = Column(String(50), default="processing")  # processing | completed | failed
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship
    user = relationship("User", backref="resumes")

    def __repr__(self):
        return f"<Resume(id={self.id}, filename='{self.filename}', status='{self.status}')>"
