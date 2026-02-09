"""
Resume Pydantic Schemas

Request/response models for resume-related operations.
"""

from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any


class ResumeResponse(BaseModel):
    """Schema for resume response."""
    id: int
    user_id: int
    filename: str
    status: str
    parsed_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ResumeUploadResponse(BaseModel):
    """Schema for resume upload response."""
    message: str
    resume_id: int
    data: Optional[Dict[str, Any]] = None
