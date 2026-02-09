"""
System Settings Pydantic Schemas

Request/response models for system configuration.
"""

from pydantic import BaseModel
from typing import Optional


class SystemSettingsUpdate(BaseModel):
    """Schema for updating system settings (admin only)."""
    active_llm_provider: str  # "groq" | "gemini" | "openai"
    groq_api_key: str = ""
    gemini_api_key: str = ""
    openai_api_key: str = ""


class SystemSettingsResponse(BaseModel):
    """Schema for system settings response (with masked keys)."""
    active_llm_provider: str
    groq_api_key: str  # Masked
    gemini_api_key: str  # Masked
    openai_api_key: str  # Masked
