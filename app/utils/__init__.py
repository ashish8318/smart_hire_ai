"""
Utility functions and helpers for Smart Hire AI.

Provides security utilities, JWT token management, logging, and error handling.
"""

from app.utils.security import (
    hash_password,
    verify_password,
    validate_password,
    validate_password_simple,
)

from app.utils.jwt_utils import (
    create_access_token,
    verify_token,
    get_user_id_from_token,
    get_user_type_from_token,
    is_token_expired,
    get_token_expiration_time,
)

__all__ = [
    # Security
    "hash_password",
    "verify_password",
    "validate_password",
    "validate_password_simple",
    # JWT
    "create_access_token",
    "verify_token",
    "get_user_id_from_token",
    "get_user_type_from_token",
    "is_token_expired",
    "get_token_expiration_time",
]

