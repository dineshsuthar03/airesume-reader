"""
Resume CRUD Operations

Database operations for resume management.
"""

from sqlalchemy.orm import Session
from app.models.resume import Resume
from typing import List, Optional


def get_resume(db: Session, resume_id: int):
    """Get resume by ID."""
    return db.query(Resume).filter(Resume.id == resume_id).first()


def get_user_resumes(db: Session, user_id: int):
    """Get all resumes for a specific user."""
    return db.query(Resume).filter(Resume.user_id == user_id).all()


def get_all_resumes(db: Session, skip: int = 0, limit: int = 100):
    """Get all resumes with pagination (admin)."""
    return db.query(Resume).offset(skip).limit(limit).all()


def create_resume(db: Session, user_id: int, filename: str, file_path: str):
    """
    Create a new resume record.

    Args:
        db: Database session
        user_id: ID of user who uploaded the resume
        filename: Original filename
        file_path: Path where file is stored

    Returns:
        Resume: Created resume object
    """
    db_resume = Resume(
        user_id=user_id,
        filename=filename,
        file_path=file_path,
        status="processing"
    )
    db.add(db_resume)
    db.commit()
    db.refresh(db_resume)
    return db_resume


def update_resume(
    db: Session,
    resume_id: int,
    extracted_text: Optional[str] = None,
    parsed_data: Optional[dict] = None,
    status: Optional[str] = None,
    error_message: Optional[str] = None
):
    """
    Update resume with processing results.

    Args:
        db: Database session
        resume_id: Resume ID
        extracted_text: OCR extracted text
        parsed_data: LLM parsed data
        status: Processing status
        error_message: Error message if failed

    Returns:
        Resume: Updated resume object
    """
    resume = get_resume(db, resume_id)
    if resume:
        if extracted_text is not None:
            resume.extracted_text = extracted_text
        if parsed_data is not None:
            resume.parsed_data = parsed_data
        if status is not None:
            resume.status = status
        if error_message is not None:
            resume.error_message = error_message

        db.commit()
        db.refresh(resume)
    return resume


def delete_resume(db: Session, resume_id: int):
    """Delete a resume."""
    resume = get_resume(db, resume_id)
    if resume:
        db.delete(resume)
        db.commit()
    return resume
