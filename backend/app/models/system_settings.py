"""
System Settings Model

SQLAlchemy model for storing system configuration.
Used for admin-configurable settings like active LLM provider and API keys.
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from sqlalchemy.sql import func
from app.db.database import Base


class SystemSettings(Base):
    """
    System settings model for dynamic configuration.

    Predefined setting keys:
    - 'active_llm_provider': 'groq' | 'gemini' | 'openai'
    - 'groq_api_key': encrypted API key
    - 'gemini_api_key': encrypted API key
    - 'openai_api_key': encrypted API key
    """

    __tablename__ = "system_settings"

    id = Column(Integer, primary_key=True, index=True)
    setting_key = Column(String(100), unique=True, index=True, nullable=False)
    setting_value = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        # Mask sensitive values in repr
        display_value = "***" if "api_key" in self.setting_key else self.setting_value
        return f"<SystemSettings(key='{self.setting_key}', value='{display_value}')>"
