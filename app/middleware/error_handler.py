"""
Global error handling middleware for Smart Hire AI.

Provides centralized exception handling and standardized error responses.
"""

from typing import List, Optional
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
from app.utils.exceptions import (
    SmartHireException,
    ValidationError,
    AuthenticationError,
    AuthorizationError,
    NotFoundError,
    DatabaseError,
    EmbeddingError,
    FileError,
    DuplicateError,
    ConflictError,
    ExternalServiceError,
)
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ErrorDetail:
    """Error detail for field-level errors."""

    def __init__(self, field: str, message: str):
        """
        Initialize error detail.

        Args:
            field: Field name
            message: Error message
        """
        self.field = field
        self.message = message

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {"field": self.field, "message": self.message}


class ErrorResponse:
    """Standardized error response."""

    def __init__(
        self,
        status_code: int,
        message: str,
        details: Optional[List[ErrorDetail]] = None,
    ):
        """
        Initialize error response.

        Args:
            status_code: HTTP status code
            message: Error message
            details: Optional list of field-level error details
        """
        self.status_code = status_code
        self.message = message
        self.details = details or []

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        response = {
            "status_code": self.status_code,
            "message": self.message,
        }

        if self.details:
            response["details"] = [detail.to_dict() for detail in self.details]

        return response


def register_error_handlers(app: FastAPI) -> None:
    """
    Register all error handlers with the FastAPI app.

    Args:
        app: FastAPI application instance
    """

    @app.exception_handler(ValidationError)
    async def validation_error_handler(request: Request, exc: ValidationError):
        """Handle validation errors."""
        logger.warning(f"Validation error: {exc.message}")

        details = []
        if exc.field:
            details.append(ErrorDetail(exc.field, exc.message))

        error_response = ErrorResponse(
            status_code=exc.status_code,
            message=exc.message,
            details=details if details else None,
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=error_response.to_dict(),
        )

    @app.exception_handler(AuthenticationError)
    async def authentication_error_handler(request: Request, exc: AuthenticationError):
        """Handle authentication errors."""
        logger.warning(f"Authentication error: {exc.message}")

        error_response = ErrorResponse(
            status_code=exc.status_code,
            message=exc.message,
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=error_response.to_dict(),
        )

    @app.exception_handler(AuthorizationError)
    async def authorization_error_handler(request: Request, exc: AuthorizationError):
        """Handle authorization errors."""
        logger.warning(f"Authorization error: {exc.message}")

        error_response = ErrorResponse(
            status_code=exc.status_code,
            message=exc.message,
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=error_response.to_dict(),
        )

    @app.exception_handler(NotFoundError)
    async def not_found_error_handler(request: Request, exc: NotFoundError):
        """Handle not found errors."""
        logger.warning(f"Not found error: {exc.message}")

        error_response = ErrorResponse(
            status_code=exc.status_code,
            message=exc.message,
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=error_response.to_dict(),
        )

    @app.exception_handler(DatabaseError)
    async def database_error_handler(request: Request, exc: DatabaseError):
        """Handle database errors."""
        logger.error(f"Database error: {exc.message}")

        error_response = ErrorResponse(
            status_code=exc.status_code,
            message="Database operation failed",
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=error_response.to_dict(),
        )

    @app.exception_handler(EmbeddingError)
    async def embedding_error_handler(request: Request, exc: EmbeddingError):
        """Handle embedding errors."""
        logger.error(f"Embedding error: {exc.message}")

        error_response = ErrorResponse(
            status_code=exc.status_code,
            message="Embedding operation failed",
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=error_response.to_dict(),
        )

    @app.exception_handler(FileError)
    async def file_error_handler(request: Request, exc: FileError):
        """Handle file errors."""
        logger.warning(f"File error: {exc.message}")

        error_response = ErrorResponse(
            status_code=exc.status_code,
            message=exc.message,
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=error_response.to_dict(),
        )

    @app.exception_handler(DuplicateError)
    async def duplicate_error_handler(request: Request, exc: DuplicateError):
        """Handle duplicate errors."""
        logger.warning(f"Duplicate error: {exc.message}")

        error_response = ErrorResponse(
            status_code=exc.status_code,
            message=exc.message,
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=error_response.to_dict(),
        )

    @app.exception_handler(ConflictError)
    async def conflict_error_handler(request: Request, exc: ConflictError):
        """Handle conflict errors."""
        logger.warning(f"Conflict error: {exc.message}")

        error_response = ErrorResponse(
            status_code=exc.status_code,
            message=exc.message,
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=error_response.to_dict(),
        )

    @app.exception_handler(ExternalServiceError)
    async def external_service_error_handler(
        request: Request, exc: ExternalServiceError
    ):
        """Handle external service errors."""
        logger.error(f"External service error: {exc.message}")

        error_response = ErrorResponse(
            status_code=exc.status_code,
            message="External service unavailable",
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=error_response.to_dict(),
        )

    @app.exception_handler(SmartHireException)
    async def smart_hire_exception_handler(request: Request, exc: SmartHireException):
        """Handle generic Smart Hire exceptions."""
        logger.error(f"Smart Hire exception: {exc.message}")

        error_response = ErrorResponse(
            status_code=exc.status_code,
            message=exc.message,
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=error_response.to_dict(),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        """Handle Pydantic validation errors."""
        logger.warning(f"Request validation error: {exc}")

        details = []
        for error in exc.errors():
            field = ".".join(str(loc) for loc in error["loc"][1:])
            message = error["msg"]
            details.append(ErrorDetail(field, message))

        error_response = ErrorResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message="Request validation failed",
            details=details,
        )

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=error_response.to_dict(),
        )

    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
        """Handle SQLAlchemy errors."""
        logger.error(f"Database error: {str(exc)}", exc_info=True)

        error_response = ErrorResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Database operation failed",
        )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=error_response.to_dict(),
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """Handle all other exceptions."""
        logger.error(f"Unexpected error: {str(exc)}", exc_info=True)

        error_response = ErrorResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Internal server error",
        )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=error_response.to_dict(),
        )
