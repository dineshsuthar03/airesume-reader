"""
Resume Endpoints

Handles resume upload, processing, and retrieval.
Integrates OCR (pytesseract/PyMuPDF) and LLM parsing.
"""

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session
from pathlib import Path
import uuid
import traceback
from typing import List

from app.db.session import get_db
from app.api.v1.endpoints.auth import get_current_user, get_current_admin_user
from app.services.ocr_service import OCRService
from app.services.resume_parser import ResumeParser
from app.crud import resume as resume_crud
from app.schemas.resume import ResumeResponse, ResumeUploadResponse
from app.core.config import get_settings
from loguru import logger

router = APIRouter()
settings = get_settings()
ocr_service = OCRService()


@router.post("/upload", response_model=ResumeUploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Upload and process a resume.

    Steps:
    1. Validate file type and size
    2. Save file to uploads directory
    3. Extract text using OCR (pytesseract or PyMuPDF)
    4. Parse resume with LLM (using DB-configured provider)
    5. Store results in database

    Args:
        file: Uploaded resume file (PDF or image)
        current_user: Authenticated user
        db: Database session

    Returns:
        ResumeUploadResponse: Processing results with extracted data

    Raises:
        HTTPException: If validation fails or processing errors occur
    """
    try:
        # Validate file extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type '{file_ext}' not allowed. Supported: {', '.join(settings.ALLOWED_EXTENSIONS)}"
            )

        # Validate file size
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)

        if file_size > settings.MAX_FILE_SIZE:
            max_size_mb = settings.MAX_FILE_SIZE / 1024 / 1024
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File size exceeds {max_size_mb}MB limit"
            )

        # Generate unique filename
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        file_path = Path(settings.UPLOAD_DIR) / unique_filename
        file_path.parent.mkdir(parents=True, exist_ok=True)

        # Save file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        logger.info(f"File saved: {file_path} ({file_size} bytes)")

        # Create resume record
        resume = resume_crud.create_resume(
            db,
            user_id=current_user.id,
            filename=file.filename,
            file_path=str(file_path)
        )

        try:
            # Extract text using OCR
            logger.info(f"Starting OCR extraction for resume {resume.id}")
            extracted_text = ocr_service.extract_text(str(file_path))

            if not extracted_text or len(extracted_text.strip()) < 10:
                raise ValueError("OCR extracted insufficient text. File may be corrupted or unreadable.")

            # Initialize parser with db session (gets LLM config from database)
            logger.info(f"Initializing resume parser for resume {resume.id}")
            resume_parser = ResumeParser(db)

            # Parse resume with LLM
            logger.info(f"Starting LLM parsing for resume {resume.id}")
            parsed_data = resume_parser.parse_resume(extracted_text)

            # Update resume record with results
            resume_crud.update_resume(
                db,
                resume_id=resume.id,
                extracted_text=extracted_text,
                parsed_data=parsed_data,
                status="completed"
            )

            logger.info(f"Resume {resume.id} processed successfully")

            return {
                "message": "Resume processed successfully",
                "resume_id": resume.id,
                "data": parsed_data
            }

        except Exception as e:
            # Update resume with error
            error_msg = str(e)
            error_trace = traceback.format_exc()
            logger.error(f"Resume processing failed for {resume.id}: {error_msg}\n{error_trace}")

            resume_crud.update_resume(
                db,
                resume_id=resume.id,
                status="failed",
                error_message=error_msg
            )

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Resume processing failed: {error_msg}"
            )

    except HTTPException:
        raise
    except Exception as e:
        error_trace = traceback.format_exc()
        logger.error(f"Upload failed: {str(e)}\n{error_trace}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"File upload failed: {str(e)}"
        )


@router.get("/list", response_model=List[ResumeResponse])
async def list_resumes(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all resumes for current user.

    Args:
        current_user: Authenticated user
        db: Database session

    Returns:
        List[ResumeResponse]: User's resumes
    """
    resumes = resume_crud.get_user_resumes(db, current_user.id)
    return resumes


@router.get("/{resume_id}", response_model=ResumeResponse)
async def get_resume(
    resume_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get specific resume details.

    Args:
        resume_id: Resume ID
        current_user: Authenticated user
        db: Database session

    Returns:
        ResumeResponse: Resume details

    Raises:
        HTTPException: If resume not found or unauthorized
    """
    resume = resume_crud.get_resume(db, resume_id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )

    # Check authorization (owner or admin)
    if resume.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this resume"
        )

    return resume


@router.delete("/{resume_id}")
async def delete_resume(
    resume_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a resume.

    Args:
        resume_id: Resume ID
        current_user: Authenticated user
        db: Database session

    Returns:
        dict: Success message

    Raises:
        HTTPException: If resume not found or unauthorized
    """
    resume = resume_crud.get_resume(db, resume_id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )

    # Check authorization (owner or admin)
    if resume.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this resume"
        )

    # Delete file from disk
    try:
        file_path = Path(resume.file_path)
        if file_path.exists():
            file_path.unlink()
            logger.info(f"Deleted file: {file_path}")
    except Exception as e:
        logger.warning(f"Failed to delete file {resume.file_path}: {str(e)}")

    # Delete from database
    resume_crud.delete_resume(db, resume_id)
    logger.info(f"Resume {resume_id} deleted")

    return {"message": "Resume deleted successfully"}
