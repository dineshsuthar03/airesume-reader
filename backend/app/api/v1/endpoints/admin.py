"""
Admin User Management Endpoints

Admin-only endpoints for managing users.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.api.v1.endpoints.auth import get_current_admin_user
from app.crud import user as user_crud
from app.schemas.user import UserResponse
from loguru import logger

router = APIRouter()


@router.get("/users")
async def get_all_users(
    skip: int = 0,
    limit: int = 100,
    current_admin = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get all users (admin only).

    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        current_admin: Current admin user
        db: Database session

    Returns:
        dict: Dictionary with users list
    """
    users = user_crud.get_users(db, skip=skip, limit=limit)
    logger.info(f"Admin {current_admin.id} retrieved {len(users)} users")
    return {"users": users}


@router.patch("/users/{user_id}/activate")
async def activate_user(
    user_id: int,
    current_admin = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Activate a user account (admin only).

    Args:
        user_id: User ID to activate
        current_admin: Current admin user
        db: Database session

    Returns:
        dict: Success message

    Raises:
        HTTPException: If user not found
    """
    user = user_crud.get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    user_crud.update_user_status(db, user_id, is_active=True)
    logger.info(f"Admin {current_admin.id} activated user {user_id} ({user.email})")

    return {
        "message": f"User {user.email} activated successfully"
    }


@router.patch("/users/{user_id}/deactivate")
async def deactivate_user(
    user_id: int,
    current_admin = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Deactivate a user account (admin only).

    Args:
        user_id: User ID to deactivate
        current_admin: Current admin user
        db: Database session

    Returns:
        dict: Success message

    Raises:
        HTTPException: If user not found or trying to deactivate admin
    """
    user = user_crud.get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Prevent deactivating admin users
    if user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate admin users"
        )

    # Prevent admin from deactivating themselves
    if user.id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate your own account"
        )

    user_crud.update_user_status(db, user_id, is_active=False)
    logger.info(f"Admin {current_admin.id} deactivated user {user_id} ({user.email})")

    return {
        "message": f"User {user.email} deactivated successfully"
    }


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user_details(
    user_id: int,
    current_admin = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get specific user details (admin only).

    Args:
        user_id: User ID
        current_admin: Current admin user
        db: Database session

    Returns:
        UserResponse: User details

    Raises:
        HTTPException: If user not found
    """
    user = user_crud.get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user
