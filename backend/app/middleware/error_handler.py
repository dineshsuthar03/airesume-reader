"""
Error Handling Middleware

Global exception handler with comprehensive traceback logging.
"""

from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from loguru import logger
import traceback


async def global_error_handler(request: Request, exc: Exception):
    """
    Global error handler with traceback logging.

    Catches all unhandled exceptions and returns a structured error response.
    Logs full traceback for debugging.

    Args:
        request: Incoming request
        exc: Exception that was raised

    Returns:
        JSONResponse with error details
    """
    # Get full traceback
    error_trace = traceback.format_exc()

    # Log error with full context
    logger.error(
        f"Global error handler caught:\n"
        f"Path: {request.url.path}\n"
        f"Method: {request.method}\n"
        f"Client: {request.client.host if request.client else 'unknown'}\n"
        f"Error Type: {type(exc).__name__}\n"
        f"Error: {str(exc)}\n"
        f"Traceback:\n{error_trace}"
    )

    # Return structured error response
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "message": str(exc),
            "type": type(exc).__name__,
            "path": request.url.path
        }
    )


async def validation_error_handler(request: Request, exc: RequestValidationError):
    """
    Handle Pydantic validation errors with detailed information.

    Args:
        request: Incoming request
        exc: Validation error

    Returns:
        JSONResponse with validation error details
    """
    errors = exc.errors()

    # Log validation error
    logger.warning(
        f"Validation error:\n"
        f"Path: {request.url.path}\n"
        f"Method: {request.method}\n"
        f"Errors: {errors}"
    )

    # Format errors for response
    formatted_errors = []
    for error in errors:
        formatted_errors.append({
            "field": " -> ".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation error",
            "message": "Request validation failed",
            "details": formatted_errors
        }
    )
