"""
Security utilities for password hashing and verification.

Provides functions for secure password hashing using bcrypt and password validation.
"""

import re
from bcrypt import hashpw, checkpw, gensalt
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Password validation constants
MIN_PASSWORD_LENGTH = 8
BCRYPT_SALT_ROUNDS = 12


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt with salt factor of 12.
    
    Args:
        password: The plaintext password to hash
        
    Returns:
        The hashed password as a string
        
    Raises:
        ValueError: If password is empty or invalid
    """
    if not password or not isinstance(password, str):
        raise ValueError("Password must be a non-empty string")
    
    try:
        # Generate salt with 12 rounds
        salt = gensalt(rounds=BCRYPT_SALT_ROUNDS)
        # Hash the password
        hashed = hashpw(password.encode("utf-8"), salt)
        logger.debug("Password hashed successfully")
        return hashed.decode("utf-8")
    except Exception as e:
        logger.error(f"Failed to hash password: {str(e)}", exc_info=True)
        raise ValueError(f"Failed to hash password: {str(e)}")


def verify_password(password: str, password_hash: str) -> bool:
    """
    Verify a plaintext password against a bcrypt hash.
    
    Args:
        password: The plaintext password to verify
        password_hash: The bcrypt hash to verify against
        
    Returns:
        True if password matches the hash, False otherwise
        
    Raises:
        ValueError: If inputs are invalid
    """
    if not password or not isinstance(password, str):
        raise ValueError("Password must be a non-empty string")
    
    if not password_hash or not isinstance(password_hash, str):
        raise ValueError("Password hash must be a non-empty string")
    
    try:
        # Convert hash to bytes if needed
        if isinstance(password_hash, str):
            password_hash = password_hash.encode("utf-8")
        
        # Verify the password
        result = checkpw(password.encode("utf-8"), password_hash)
        logger.debug(f"Password verification result: {result}")
        return result
    except Exception as e:
        logger.error(f"Failed to verify password: {str(e)}", exc_info=True)
        raise ValueError(f"Failed to verify password: {str(e)}")


def validate_password(password: str) -> tuple[bool, str]:
    """
    Validate password against security requirements.
    
    Requirements:
    - Minimum 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit
    - At least one special character
    
    Args:
        password: The password to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not password or not isinstance(password, str):
        return False, "Password must be a non-empty string"
    
    # Check minimum length
    if len(password) < MIN_PASSWORD_LENGTH:
        return False, f"Password must be at least {MIN_PASSWORD_LENGTH} characters long"
    
    # Check for uppercase letter
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter"
    
    # Check for lowercase letter
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter"
    
    # Check for digit
    if not re.search(r"\d", password):
        return False, "Password must contain at least one digit"
    
    # Check for special character
    if not re.search(r"[!@#$%^&*()_+\-=\[\]{};:'\",.<>?/\\|`~]", password):
        return False, "Password must contain at least one special character"
    
    logger.debug("Password validation passed")
    return True, ""


def validate_password_simple(password: str) -> tuple[bool, str]:
    """
    Simple password validation - only checks minimum length.
    
    This is used for basic validation when strict requirements are not needed.
    
    Args:
        password: The password to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not password or not isinstance(password, str):
        return False, "Password must be a non-empty string"
    
    if len(password) < MIN_PASSWORD_LENGTH:
        return False, f"Password must be at least {MIN_PASSWORD_LENGTH} characters long"
    
    logger.debug("Simple password validation passed")
    return True, ""
