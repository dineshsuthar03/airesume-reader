"""
FastAPI Main Application

Main entry point for the AI Resume Reader Chatbot backend.
Configures middleware, error handlers, CORS, and includes all routers.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from pathlib import Path

from app.core.config import get_settings
from app.core.logging_config import setup_logging
from app.middleware.logging_middleware import log_requests
from app.middleware.error_handler import global_error_handler, validation_error_handler
from app.api.v1.router import api_router
from app.db.database import engine, Base
from loguru import logger

# Get settings
settings = get_settings()

# Setup logging
setup_logging(
    log_level="DEBUG" if settings.DEBUG else "INFO",
    log_dir="./logs"
)

logger.info(f"Starting {settings.APP_NAME} in {settings.ENV} mode")

# Create database tables
logger.info("Creating database tables...")
Base.metadata.create_all(bind=engine)
logger.info("Database tables created successfully")

# Create upload directory
upload_dir = Path(settings.UPLOAD_DIR)
upload_dir.mkdir(parents=True, exist_ok=True)
logger.info(f"Upload directory ready: {upload_dir}")

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="AI Resume Reader Chatbot - Production-grade resume parsing with multi-model LLM support",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    openapi_url="/openapi.json" if settings.DEBUG else None
)

# CORS Configuration
logger.info("Configuring CORS...")
if settings.ENV == "production":
    # Production: Only allow specific origins
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.FRONTEND_URL],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Process-Time"]
    )
    logger.info(f"CORS configured for production: {settings.FRONTEND_URL}")
else:
    # Development: Allow all origins
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Process-Time"]
    )
    logger.info("CORS configured for development: allow all origins")

# Custom middleware
logger.info("Adding custom middleware...")
app.middleware("http")(log_requests)

# Exception handlers
logger.info("Registering exception handlers...")
app.add_exception_handler(Exception, global_error_handler)
app.add_exception_handler(RequestValidationError, validation_error_handler)

# Include API routers
logger.info("Including API routers...")
app.include_router(api_router, prefix=settings.API_V1_PREFIX)

logger.info(f"Application startup complete! API available at {settings.API_V1_PREFIX}")


@app.on_event("startup")
async def startup_event():
    """
    Execute on application startup.
    """
    logger.info("=" * 80)
    logger.info(f"{settings.APP_NAME} - Startup Complete")
    logger.info("=" * 80)
    logger.info(f"Environment: {settings.ENV}")
    logger.info(f"Debug Mode: {settings.DEBUG}")
    logger.info(f"API Prefix: {settings.API_V1_PREFIX}")
    logger.info(f"Database: {settings.DATABASE_URL}")
    logger.info(f"Upload Directory: {settings.UPLOAD_DIR}")
    logger.info(f"Max File Size: {settings.MAX_FILE_SIZE / 1024 / 1024}MB")
    logger.info(f"Allowed Extensions: {settings.ALLOWED_EXTENSIONS}")

    if settings.DEBUG:
        logger.info(f"API Docs: {settings.BACKEND_URL}/docs")
        logger.info(f"ReDoc: {settings.BACKEND_URL}/redoc")

    logger.info("=" * 80)


@app.on_event("shutdown")
async def shutdown_event():
    """
    Execute on application shutdown.
    """
    logger.info("=" * 80)
    logger.info(f"{settings.APP_NAME} - Shutting Down")
    logger.info("=" * 80)


@app.get("/")
async def root():
    """
    Root endpoint - Application info.

    Returns:
        dict: Application metadata
    """
    return {
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "environment": settings.ENV,
        "api_docs": f"{settings.API_V1_PREFIX}/docs" if settings.DEBUG else "disabled",
        "health_check": f"{settings.API_V1_PREFIX}/health"
    }


if __name__ == "__main__":
    import uvicorn

    logger.info("Starting uvicorn server...")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_config=None  # Use Loguru instead of uvicorn's default logger
    )
