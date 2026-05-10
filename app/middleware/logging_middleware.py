"""
Logging middleware for FastAPI.

Logs API requests with method, endpoint, status code, and response time.
"""

import time
from typing import Callable
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from app.utils.logger import get_logger

logger = get_logger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging HTTP requests and responses."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request and log details.

        Args:
            request: HTTP request
            call_next: Next middleware/handler

        Returns:
            HTTP response
        """
        # Record start time
        start_time = time.time()

        # Extract request information
        method = request.method
        path = request.url.path
        query_string = request.url.query

        # Log request
        logger.info(
            f"API Request: {method} {path}",
            extra={
                "method": method,
                "path": path,
                "query_string": query_string,
                "client": request.client.host if request.client else "unknown",
            },
        )

        try:
            # Call next middleware/handler
            response = await call_next(request)

            # Calculate response time
            response_time = time.time() - start_time

            # Log response
            logger.info(
                f"API Response: {method} {path} - {response.status_code} ({response_time:.3f}s)",
                extra={
                    "method": method,
                    "path": path,
                    "status_code": response.status_code,
                    "response_time_ms": response_time * 1000,
                    "client": request.client.host if request.client else "unknown",
                },
            )

            return response

        except Exception as e:
            # Calculate response time
            response_time = time.time() - start_time

            # Log error
            logger.error(
                f"API Error: {method} {path} - {str(e)} ({response_time:.3f}s)",
                extra={
                    "method": method,
                    "path": path,
                    "error": str(e),
                    "response_time_ms": response_time * 1000,
                    "client": request.client.host if request.client else "unknown",
                },
                exc_info=True,
            )

            raise


class AuthenticationLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging authentication events."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request and log authentication events.

        Args:
            request: HTTP request
            call_next: Next middleware/handler

        Returns:
            HTTP response
        """
        # Check if this is an auth endpoint
        path = request.url.path

        if "/auth/" in path:
            method = request.method

            if "signup" in path:
                logger.info(
                    f"Signup attempt: {method} {path}",
                    extra={"event": "signup_attempt", "path": path},
                )
            elif "login" in path:
                logger.info(
                    f"Login attempt: {method} {path}",
                    extra={"event": "login_attempt", "path": path},
                )

        # Call next middleware/handler
        response = await call_next(request)

        # Log authentication success/failure
        if "/auth/" in path and response.status_code == 200:
            if "signup" in path:
                logger.info(
                    f"Signup successful: {path}",
                    extra={"event": "signup_success", "path": path},
                )
            elif "login" in path:
                logger.info(
                    f"Login successful: {path}",
                    extra={"event": "login_success", "path": path},
                )
        elif "/auth/" in path and response.status_code >= 400:
            if "signup" in path:
                logger.warning(
                    f"Signup failed: {path} - {response.status_code}",
                    extra={
                        "event": "signup_failure",
                        "path": path,
                        "status_code": response.status_code,
                    },
                )
            elif "login" in path:
                logger.warning(
                    f"Login failed: {path} - {response.status_code}",
                    extra={
                        "event": "login_failure",
                        "path": path,
                        "status_code": response.status_code,
                    },
                )

        return response
