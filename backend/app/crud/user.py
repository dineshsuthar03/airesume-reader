"""
User CRUD Operations

Database operations for user management.
"""

from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate


def get_user(db: Session, user_id: int):
    """Get user by ID."""
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str):
    """Get user by email."""
    return db.query(User).filter(User.email == email).first()


def get_user_by_username(db: Session, username: str):
    """Get user by username."""
    return db.query(User).filter(User.username == username).first()


def get_users(db: Session, skip: int = 0, limit: int = 100):
    """Get list of users with pagination."""
    return db.query(User).offset(skip).limit(limit).all()


def create_user(db: Session, user_data: UserCreate, hashed_password: str):
    """
    Create a new user.

    Args:
        db: Database session
        user_data: User creation data
        hashed_password: Pre-hashed password

    Returns:
        User: Created user object
    """
    db_user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hashed_password,
        is_active=True,
        is_admin=False
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user_status(db: Session, user_id: int, is_active: bool):
    """
    Update user active status.

    Args:
        db: Database session
        user_id: User ID
        is_active: New active status

    Returns:
        User: Updated user object
    """
    user = get_user(db, user_id)
    if user:
        user.is_active = is_active
        db.commit()
        db.refresh(user)
    return user


def delete_user(db: Session, user_id: int):
    """Delete a user."""
    user = get_user(db, user_id)
    if user:
        db.delete(user)
        db.commit()
    return user
