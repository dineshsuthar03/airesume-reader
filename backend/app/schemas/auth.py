"""
Authentication Pydantic Schemas

Request/response models for authentication.
"""

from pydantic import BaseModel
from typing import Optional


class Token(BaseModel):
    """JWT token response schema."""
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """JWT token payload data."""
    email: Optional[str] = None
    user_id: Optional[int] = None
    is_admin: Optional[bool] = None
