"""
Logging Middleware

Logs all requests and responses with timing information.
"""

from fastapi import Request
from loguru import logger
import time


async def log_requests(request: Request, call_next):
    """
    Middleware to log all requests and responses.

    Args:
        request: Incoming request
        call_next: Next middleware/endpoint handler

    Returns:
        Response with added timing header
    """
    start_time = time.time()

    # Log request
    logger.info(f"Request: {request.method} {request.url.path}")

    try:
        response = await call_next(request)

        # Calculate processing time
        process_time = time.time() - start_time

        # Log response
        logger.info(
            f"Response: {response.status_code} | "
            f"Time: {process_time:.3f}s | "
            f"Path: {request.url.path}"
        )

        # Add processing time to response headers
        response.headers["X-Process-Time"] = f"{process_time:.3f}"

        return response

    except Exception as e:
        process_time = time.time() - start_time
        logger.error(
            f"Request failed: {request.method} {request.url.path} | "
            f"Time: {process_time:.3f}s | Error: {str(e)}"
        )
        raise
