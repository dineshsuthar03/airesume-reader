"""
Database Configuration

Sets up SQLAlchemy engine and declarative base.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import get_settings

settings = get_settings()

# Create database engine
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create declarative base
Base = declarative_base()


def init_db():
    """
    Initialize database by creating all tables.

    Should be called on application startup.
    """
    from app.models import user, resume, system_settings  # noqa: F401
    Base.metadata.create_all(bind=engine)
