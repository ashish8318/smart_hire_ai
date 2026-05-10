"""
Input validation utilities for Smart Hire AI.

Provides validators for email format, password strength, file formats/sizes,
and job fields.
"""

import re
from typing import Optional, List
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Email regex pattern (RFC 5322 simplified)
EMAIL_PATTERN = re.compile(
    r"^[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$"
)

# Password requirements
MIN_PASSWORD_LENGTH = 8
PASSWORD_PATTERN = re.compile(
    r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$"
)

# Allowed file formats
ALLOWED_RESUME_FORMATS = {"pdf", "docx", "doc"}
MAX_RESUME_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB

# Job field constraints
MIN_JOB_TITLE_LENGTH = 3
MAX_JOB_TITLE_LENGTH = 255
MIN_JOB_DESCRIPTION_LENGTH = 10
MAX_JOB_DESCRIPTION_LENGTH = 10000


def validate_email(email: str) -> bool:
    """
    Validate email format.

    Args:
        email: Email address to validate

    Returns:
        True if email is valid, False otherwise
    """
    if not isinstance(email, str):
        logger.warning(f"Email validation failed: not a string")
        return False

    if not email or len(email) > 254:
        logger.warning(f"Email validation failed: invalid length")
        return False

    if not EMAIL_PATTERN.match(email):
        logger.warning(f"Email validation failed: invalid format")
        return False

    return True


def validate_password_strength(password: str) -> tuple[bool, Optional[str]]:
    """
    Validate password strength.

    Password must:
    - Be at least 8 characters long
    - Contain at least one uppercase letter
    - Contain at least one lowercase letter
    - Contain at least one digit
    - Contain at least one special character (@$!%*?&)

    Args:
        password: Password to validate

    Returns:
        Tuple of (is_valid, error_message)
        - is_valid: True if password is strong, False otherwise
        - error_message: Error message if invalid, None if valid
    """
    if not isinstance(password, str):
        return False, "Password must be a string"

    if len(password) < MIN_PASSWORD_LENGTH:
        return False, f"Password must be at least {MIN_PASSWORD_LENGTH} characters long"

    if not PASSWORD_PATTERN.match(password):
        return (
            False,
            "Password must contain uppercase, lowercase, digit, and special character (@$!%*?&)",
        )

    return True, None


def validate_file_format(filename: str, allowed_formats: Optional[List[str]] = None) -> bool:
    """
    Validate file format.

    Args:
        filename: Name of the file
        allowed_formats: List of allowed file extensions (default: ALLOWED_RESUME_FORMATS)

    Returns:
        True if file format is allowed, False otherwise
    """
    if not isinstance(filename, str):
        logger.warning(f"File format validation failed: filename not a string")
        return False

    if not filename:
        logger.warning(f"File format validation failed: empty filename")
        return False

    if allowed_formats is None:
        allowed_formats = ALLOWED_RESUME_FORMATS

    # Extract file extension
    if "." not in filename:
        logger.warning(f"File format validation failed: no extension in {filename}")
        return False

    extension = filename.rsplit(".", 1)[-1].lower()

    if extension not in allowed_formats:
        logger.warning(
            f"File format validation failed: {extension} not in {allowed_formats}"
        )
        return False

    return True


def validate_file_size(file_size: int, max_size: int = MAX_RESUME_SIZE_BYTES) -> bool:
    """
    Validate file size.

    Args:
        file_size: Size of the file in bytes
        max_size: Maximum allowed file size in bytes (default: 10 MB)

    Returns:
        True if file size is within limit, False otherwise
    """
    if not isinstance(file_size, int) or file_size < 0:
        logger.warning(f"File size validation failed: invalid size {file_size}")
        return False

    if file_size > max_size:
        logger.warning(
            f"File size validation failed: {file_size} bytes exceeds {max_size} bytes"
        )
        return False

    return True


def validate_job_title(title: str) -> tuple[bool, Optional[str]]:
    """
    Validate job title.

    Args:
        title: Job title to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not isinstance(title, str):
        return False, "Job title must be a string"

    if len(title) < MIN_JOB_TITLE_LENGTH:
        return False, f"Job title must be at least {MIN_JOB_TITLE_LENGTH} characters"

    if len(title) > MAX_JOB_TITLE_LENGTH:
        return False, f"Job title must not exceed {MAX_JOB_TITLE_LENGTH} characters"

    if not title.strip():
        return False, "Job title cannot be empty or whitespace only"

    return True, None


def validate_job_description(description: str) -> tuple[bool, Optional[str]]:
    """
    Validate job description.

    Args:
        description: Job description to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not isinstance(description, str):
        return False, "Job description must be a string"

    if len(description) < MIN_JOB_DESCRIPTION_LENGTH:
        return (
            False,
            f"Job description must be at least {MIN_JOB_DESCRIPTION_LENGTH} characters",
        )

    if len(description) > MAX_JOB_DESCRIPTION_LENGTH:
        return (
            False,
            f"Job description must not exceed {MAX_JOB_DESCRIPTION_LENGTH} characters",
        )

    if not description.strip():
        return False, "Job description cannot be empty or whitespace only"

    return True, None


def validate_job_fields(
    title: Optional[str] = None,
    description: Optional[str] = None,
    location: Optional[str] = None,
    salary_range: Optional[str] = None,
) -> tuple[bool, Optional[str]]:
    """
    Validate job fields.

    Args:
        title: Job title
        description: Job description
        location: Job location
        salary_range: Salary range

    Returns:
        Tuple of (is_valid, error_message)
    """
    if title is not None:
        is_valid, error_msg = validate_job_title(title)
        if not is_valid:
            return False, error_msg

    if description is not None:
        is_valid, error_msg = validate_job_description(description)
        if not is_valid:
            return False, error_msg

    if location is not None:
        if not isinstance(location, str):
            return False, "Location must be a string"
        if len(location) > 255:
            return False, "Location must not exceed 255 characters"

    if salary_range is not None:
        if not isinstance(salary_range, str):
            return False, "Salary range must be a string"
        if len(salary_range) > 100:
            return False, "Salary range must not exceed 100 characters"

    return True, None


def validate_user_id(user_id: int) -> bool:
    """
    Validate user ID.

    Args:
        user_id: User ID to validate

    Returns:
        True if user ID is valid, False otherwise
    """
    if not isinstance(user_id, int):
        logger.warning(f"User ID validation failed: not an integer")
        return False

    if user_id <= 0:
        logger.warning(f"User ID validation failed: not positive")
        return False

    return True


def validate_job_id(job_id: int) -> bool:
    """
    Validate job ID.

    Args:
        job_id: Job ID to validate

    Returns:
        True if job ID is valid, False otherwise
    """
    if not isinstance(job_id, int):
        logger.warning(f"Job ID validation failed: not an integer")
        return False

    if job_id <= 0:
        logger.warning(f"Job ID validation failed: not positive")
        return False

    return True
