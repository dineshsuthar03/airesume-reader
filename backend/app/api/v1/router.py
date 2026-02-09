"""
API v1 Router

Central router that includes all API v1 endpoints.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, resume, admin, settings, health

# Create main API router
api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(
    health.router,
    tags=["health"]
)

api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["authentication"]
)

api_router.include_router(
    resume.router,
    prefix="/resume",
    tags=["resume"]
)

api_router.include_router(
    admin.router,
    prefix="/admin",
    tags=["admin"]
)

api_router.include_router(
    settings.router,
    prefix="/admin",
    tags=["settings"]
)
