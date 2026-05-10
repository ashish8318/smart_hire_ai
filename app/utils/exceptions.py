"""
Custom exception classes for Smart Hire AI.

Defines domain-specific exceptions for different error scenarios.
"""


class SmartHireException(Exception):
    """Base exception for Smart Hire AI."""

    def __init__(self, message: str, status_code: int = 500):
        """
        Initialize exception.

        Args:
            message: Error message
            status_code: HTTP status code
        """
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class ValidationError(SmartHireException):
    """Raised when input validation fails."""

    def __init__(self, message: str, field: str = None):
        """
        Initialize validation error.

        Args:
            message: Error message
            field: Field name that caused the error
        """
        self.field = field
        super().__init__(message, status_code=400)


class AuthenticationError(SmartHireException):
    """Raised when authentication fails."""

    def __init__(self, message: str = "Authentication failed"):
        """
        Initialize authentication error.

        Args:
            message: Error message
        """
        super().__init__(message, status_code=401)


class AuthorizationError(SmartHireException):
    """Raised when authorization fails."""

    def __init__(self, message: str = "Access denied"):
        """
        Initialize authorization error.

        Args:
            message: Error message
        """
        super().__init__(message, status_code=403)


class NotFoundError(SmartHireException):
    """Raised when a resource is not found."""

    def __init__(self, message: str, resource_type: str = None, resource_id: str = None):
        """
        Initialize not found error.

        Args:
            message: Error message
            resource_type: Type of resource not found
            resource_id: ID of resource not found
        """
        self.resource_type = resource_type
        self.resource_id = resource_id
        super().__init__(message, status_code=404)


class DatabaseError(SmartHireException):
    """Raised when database operation fails."""

    def __init__(self, message: str = "Database operation failed"):
        """
        Initialize database error.

        Args:
            message: Error message
        """
        super().__init__(message, status_code=500)


class EmbeddingError(SmartHireException):
    """Raised when embedding generation or retrieval fails."""

    def __init__(self, message: str = "Embedding operation failed"):
        """
        Initialize embedding error.

        Args:
            message: Error message
        """
        super().__init__(message, status_code=500)


class FileError(SmartHireException):
    """Raised when file operation fails."""

    def __init__(self, message: str, file_name: str = None):
        """
        Initialize file error.

        Args:
            message: Error message
            file_name: Name of file that caused the error
        """
        self.file_name = file_name
        super().__init__(message, status_code=400)


class DuplicateError(SmartHireException):
    """Raised when attempting to create a duplicate resource."""

    def __init__(self, message: str, resource_type: str = None):
        """
        Initialize duplicate error.

        Args:
            message: Error message
            resource_type: Type of resource that is duplicate
        """
        self.resource_type = resource_type
        super().__init__(message, status_code=409)


class ConflictError(SmartHireException):
    """Raised when operation conflicts with existing state."""

    def __init__(self, message: str):
        """
        Initialize conflict error.

        Args:
            message: Error message
        """
        super().__init__(message, status_code=409)


class ExternalServiceError(SmartHireException):
    """Raised when external service call fails."""

    def __init__(self, message: str, service_name: str = None):
        """
        Initialize external service error.

        Args:
            message: Error message
            service_name: Name of external service
        """
        self.service_name = service_name
        super().__init__(message, status_code=503)
