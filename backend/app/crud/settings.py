"""
System Settings CRUD Operations

Database operations for system configuration.
Handles LLM provider settings with encrypted API keys.
"""

from sqlalchemy.orm import Session
from app.models.system_settings import SystemSettings
from app.core.encryption import decrypt_api_key
from loguru import logger


def get_setting(db: Session, setting_key: str):
    """
    Get a system setting by key.

    Args:
        db: Database session
        setting_key: Setting key name

    Returns:
        SystemSettings: Setting object or None
    """
    return db.query(SystemSettings).filter(
        SystemSettings.setting_key == setting_key
    ).first()


def upsert_setting(db: Session, setting_key: str, setting_value: str):
    """
    Insert or update a system setting.

    Args:
        db: Database session
        setting_key: Setting key name
        setting_value: Setting value (encrypted for API keys)

    Returns:
        SystemSettings: Created or updated setting
    """
    setting = get_setting(db, setting_key)

    if setting:
        # Update existing
        setting.setting_value = setting_value
        logger.info(f"Updated setting: {setting_key}")
    else:
        # Create new
        setting = SystemSettings(
            setting_key=setting_key,
            setting_value=setting_value
        )
        db.add(setting)
        logger.info(f"Created setting: {setting_key}")

    db.commit()
    db.refresh(setting)
    return setting


def get_active_llm_config(db: Session):
    """
    Get active LLM provider and its API key.

    This is the key function used by ResumeParser to get
    the current LLM configuration from the database.

    Args:
        db: Database session

    Returns:
        dict: {'provider': str, 'api_key': str}

    Raises:
        ValueError: If no active provider or API key configured
    """
    # Get active provider
    provider_setting = get_setting(db, "active_llm_provider")
    if not provider_setting:
        raise ValueError(
            "No active LLM provider configured. "
            "Admin must set this in system settings."
        )

    provider = provider_setting.setting_value
    logger.info(f"Active LLM provider: {provider}")

    # Get API key for this provider
    key_setting = get_setting(db, f"{provider}_api_key")

    if not key_setting or not key_setting.setting_value:
        raise ValueError(
            f"No API key found for {provider}. "
            f"Admin must configure this in system settings."
        )

    # Decrypt the API key
    try:
        decrypted_key = decrypt_api_key(key_setting.setting_value)
        logger.info(f"Retrieved API key for {provider}")
    except Exception as e:
        logger.error(f"Failed to decrypt API key for {provider}: {str(e)}")
        raise ValueError(f"Failed to decrypt API key for {provider}")

    return {
        "provider": provider,
        "api_key": decrypted_key
    }


def get_all_settings(db: Session):
    """Get all system settings."""
    return db.query(SystemSettings).all()


def delete_setting(db: Session, setting_key: str):
    """Delete a system setting."""
    setting = get_setting(db, setting_key)
    if setting:
        db.delete(setting)
        db.commit()
        logger.info(f"Deleted setting: {setting_key}")
    return setting
