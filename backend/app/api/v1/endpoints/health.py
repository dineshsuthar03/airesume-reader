"""
Health Check Endpoint

Simple endpoint for monitoring and load balancer health checks.
"""

from fastapi import APIRouter
from datetime import datetime

router = APIRouter()


@router.get("/health")
async def health_check():
    """
    Health check endpoint.

    Returns:
        dict: Service status and timestamp
    """
    return {
        "status": "healthy",
        "service": "AI Resume Reader",
        "timestamp": datetime.now().isoformat()
    }


@router.get("/")
async def root():
    """
    Root endpoint.

    Returns:
        dict: API information
    """
    return {
        "message": "AI Resume Reader API",
        "version": "1.0.0",
        "docs": "/docs"
    }
