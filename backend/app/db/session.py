"""
Database Session Management

Provides dependency for FastAPI endpoints to get database sessions.
"""

from app.db.database import SessionLocal


def get_db():
    """
    Dependency for getting database session.

    Yields a database session and ensures it's closed after use.

    Usage:
        @app.get("/items")
        def read_items(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
