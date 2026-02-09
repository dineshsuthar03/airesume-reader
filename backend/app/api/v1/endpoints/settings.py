"""
Admin System Settings Endpoints

Admin-only endpoints for managing system configuration.
Enables dynamic LLM provider switching without server restart!
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.v1.endpoints.auth import get_current_admin_user
from app.crud import settings as settings_crud
from app.schemas.settings import SystemSettingsUpdate, SystemSettingsResponse
from app.core.encryption import encrypt_api_key, decrypt_api_key
from loguru import logger

router = APIRouter()


@router.get("/settings", response_model=SystemSettingsResponse)
async def get_system_settings(
    current_admin = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get current system settings (admin only).

    Returns masked API keys for security.

    Args:
        current_admin: Current admin user
        db: Database session

    Returns:
        SystemSettingsResponse: Current settings with masked keys
    """
    try:
        # Get active provider
        active_provider_setting = settings_crud.get_setting(db, "active_llm_provider")
        active_provider = active_provider_setting.setting_value if active_provider_setting else "groq"

        # Get API keys (encrypted in database)
        groq_key_setting = settings_crud.get_setting(db, "groq_api_key")
        gemini_key_setting = settings_crud.get_setting(db, "gemini_api_key")
        openai_key_setting = settings_crud.get_setting(db, "openai_api_key")

        # Mask API keys for security (show only last 4 characters)
        def mask_key(encrypted_value):
            if not encrypted_value:
                return ""
            try:
                decrypted = decrypt_api_key(encrypted_value)
                if len(decrypted) > 4:
                    return "***" + decrypted[-4:]
                return "***"
            except Exception as e:
                logger.warning(f"Failed to decrypt key for masking: {str(e)}")
                return ""

        logger.info(f"Admin {current_admin.id} retrieved system settings")

        return {
            "active_llm_provider": active_provider,
            "groq_api_key": mask_key(groq_key_setting.setting_value) if groq_key_setting else "",
            "gemini_api_key": mask_key(gemini_key_setting.setting_value) if gemini_key_setting else "",
            "openai_api_key": mask_key(openai_key_setting.setting_value) if openai_key_setting else "",
        }

    except Exception as e:
        logger.error(f"Failed to get system settings: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve system settings"
        )


@router.post("/settings")
async def update_system_settings(
    settings_data: SystemSettingsUpdate,
    current_admin = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Update system settings (admin only).

    This is the game-changer: Admin can switch LLM providers
    without restarting the server! API keys are encrypted before storage.

    Args:
        settings_data: New settings data
        current_admin: Current admin user
        db: Database session

    Returns:
        dict: Success message

    Raises:
        HTTPException: If validation fails or update errors
    """
    try:
        # Validate provider
        valid_providers = ["groq", "gemini", "openai"]
        if settings_data.active_llm_provider not in valid_providers:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid provider. Must be one of: {', '.join(valid_providers)}"
            )

        # Check that the selected provider has an API key
        provider_key_map = {
            "groq": settings_data.groq_api_key,
            "gemini": settings_data.gemini_api_key,
            "openai": settings_data.openai_api_key
        }

        selected_key = provider_key_map[settings_data.active_llm_provider]

        # If key is empty or masked, check if one exists in database
        if not selected_key or selected_key.startswith("***"):
            existing_key = settings_crud.get_setting(
                db,
                f"{settings_data.active_llm_provider}_api_key"
            )
            if not existing_key or not existing_key.setting_value:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"API key required for {settings_data.active_llm_provider}"
                )
            # If masked, we keep existing key, so we're good
        else:
            # New key provided, will be encrypted and stored below
            pass

        # Update active provider
        settings_crud.upsert_setting(
            db,
            setting_key="active_llm_provider",
            setting_value=settings_data.active_llm_provider
        )
        logger.info(f"Updated active LLM provider to: {settings_data.active_llm_provider}")

        # Update API keys (encrypt before storing)
        # Only update if new key provided (not masked)
        if settings_data.groq_api_key and not settings_data.groq_api_key.startswith("***"):
            encrypted_groq = encrypt_api_key(settings_data.groq_api_key)
            settings_crud.upsert_setting(db, "groq_api_key", encrypted_groq)
            logger.info("Updated Groq API key")

        if settings_data.gemini_api_key and not settings_data.gemini_api_key.startswith("***"):
            encrypted_gemini = encrypt_api_key(settings_data.gemini_api_key)
            settings_crud.upsert_setting(db, "gemini_api_key", encrypted_gemini)
            logger.info("Updated Gemini API key")

        if settings_data.openai_api_key and not settings_data.openai_api_key.startswith("***"):
            encrypted_openai = encrypt_api_key(settings_data.openai_api_key)
            settings_crud.upsert_setting(db, "openai_api_key", encrypted_openai)
            logger.info("Updated OpenAI API key")

        logger.info(
            f"Admin {current_admin.id} updated system settings: "
            f"provider={settings_data.active_llm_provider}"
        )

        return {
            "message": "System settings updated successfully. "
                      "New LLM provider will be used for next resume upload."
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update system settings: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update system settings: {str(e)}"
        )
