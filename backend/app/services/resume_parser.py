"""
Resume Parser Service

Uses LLM to parse resume text and extract structured data.
Gets active LLM provider from database settings (dynamic configuration).
"""

import json
from sqlalchemy.orm import Session
from app.services.llm_service import LLMService
from loguru import logger


class ResumeParser:
    """Service for parsing resume text into structured data using LLM."""

    def __init__(self, db: Session):
        """
        Initialize parser with database session to get LLM config.

        This enables dynamic LLM provider switching via admin settings
        without requiring server restart.

        Args:
            db: Database session for retrieving settings

        Raises:
            ValueError: If LLM configuration is not found or invalid
        """
        from app.crud import settings as settings_crud

        # Get active LLM provider and API key from database
        try:
            llm_config = settings_crud.get_active_llm_config(db)
            self.llm = LLMService(
                provider=llm_config["provider"],
                api_key=llm_config["api_key"]
            )
            logger.info(f"ResumeParser initialized with provider: {llm_config['provider']}")
        except Exception as e:
            logger.error(f"Failed to initialize LLM: {str(e)}")
            raise ValueError(f"LLM configuration error: {str(e)}")

    def parse_resume(self, text: str) -> dict:
        """
        Parse resume text and extract structured data.

        Args:
            text: Raw resume text from OCR

        Returns:
            dict: Structured resume data with fields:
                - name, email, phone, skills, years_of_experience,
                - education, current_job, companies, linkedin,
                - certifications, location

        Raises:
            ValueError: If parsing fails or LLM returns invalid JSON
        """
        prompt = f"""
You are a resume parser. Extract the following information from the resume text below.
Return ONLY a valid JSON object with these exact fields:

{{
    "name": "Full name",
    "email": "Email address",
    "phone": "Phone number",
    "skills": ["skill1", "skill2", "..."],
    "years_of_experience": "X years",
    "education": ["Degree, Major, Institution"],
    "current_job": "Current or last job title",
    "companies": ["Company1", "Company2", "..."],
    "linkedin": "LinkedIn URL (if found)",
    "certifications": ["Cert1", "Cert2", "..."] (if found),
    "location": "Location (if found)"
}}

If a field is not found, use null for strings or [] for arrays.

Resume Text:
{text}

JSON:
"""

        try:
            response = self.llm.generate(prompt, temperature=0.1)

            # Extract JSON from response (handle markdown code blocks)
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                response = response.split("```")[1].split("```")[0].strip()

            parsed_data = json.loads(response)
            logger.info("Resume parsed successfully")
            return parsed_data

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON: {str(e)}")
            logger.error(f"LLM Response: {response}")
            raise ValueError(f"Failed to parse resume data - invalid JSON from LLM")
        except Exception as e:
            logger.error(f"Resume parsing failed: {str(e)}")
            raise ValueError(f"Resume parsing failed: {str(e)}")
