"""
JWT token generation and validation utilities.

Provides functions for creating, verifying, and managing JWT tokens for authentication.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


def create_access_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT access token.
    
    Args:
        data: Dictionary containing token claims (user_id, user_type, etc.)
        expires_delta: Optional custom expiration time. If not provided, uses JWT_EXPIRATION_HOURS from config
        
    Returns:
        Encoded JWT token as a string
        
    Raises:
        ValueError: If token creation fails
    """
    try:
        if not data or not isinstance(data, dict):
            raise ValueError("Data must be a non-empty dictionary")
        
        # Create a copy to avoid modifying the original
        to_encode = data.copy()
        
        # Set expiration time
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(
                hours=settings.jwt_expiration_hours
            )
        
        # Add standard claims
        to_encode.update({
            "exp": expire,
            "iat": datetime.now(timezone.utc),
        })
        
        # Encode the token
        encoded_jwt = jwt.encode(
            to_encode,
            settings.secret_key,
            algorithm=settings.jwt_algorithm
        )
        
        logger.debug(f"JWT token created successfully for user_id: {data.get('user_id')}")
        return encoded_jwt
        
    except Exception as e:
        logger.error(f"Failed to create JWT token: {str(e)}", exc_info=True)
        raise ValueError(f"Failed to create JWT token: {str(e)}")


def verify_token(token: str) -> Dict[str, Any]:
    """
    Verify and decode a JWT token.
    
    Args:
        token: The JWT token to verify
        
    Returns:
        Dictionary containing the decoded token claims
        
    Raises:
        ValueError: If token is invalid or expired
    """
    try:
        if not token or not isinstance(token, str):
            raise ValueError("Token must be a non-empty string")
        
        # Decode and verify the token
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.jwt_algorithm]
        )
        
        logger.debug(f"JWT token verified successfully for user_id: {payload.get('user_id')}")
        return payload
        
    except JWTError as e:
        logger.error(f"JWT token verification failed: {str(e)}", exc_info=True)
        raise ValueError(f"Invalid or expired token: {str(e)}")
    except Exception as e:
        logger.error(f"Failed to verify JWT token: {str(e)}", exc_info=True)
        raise ValueError(f"Failed to verify JWT token: {str(e)}")


def get_user_id_from_token(token: str) -> int:
    """
    Extract user_id from a JWT token.
    
    Args:
        token: The JWT token
        
    Returns:
        The user_id from the token
        
    Raises:
        ValueError: If token is invalid or doesn't contain user_id
    """
    try:
        payload = verify_token(token)
        user_id = payload.get("user_id")
        
        if not user_id:
            raise ValueError("Token does not contain user_id")
        
        return user_id
        
    except Exception as e:
        logger.error(f"Failed to extract user_id from token: {str(e)}", exc_info=True)
        raise ValueError(f"Failed to extract user_id from token: {str(e)}")


def get_user_type_from_token(token: str) -> str:
    """
    Extract user_type from a JWT token.
    
    Args:
        token: The JWT token
        
    Returns:
        The user_type from the token (user or recruiter)
        
    Raises:
        ValueError: If token is invalid or doesn't contain user_type
    """
    try:
        payload = verify_token(token)
        user_type = payload.get("user_type")
        
        if not user_type:
            raise ValueError("Token does not contain user_type")
        
        return user_type
        
    except Exception as e:
        logger.error(f"Failed to extract user_type from token: {str(e)}", exc_info=True)
        raise ValueError(f"Failed to extract user_type from token: {str(e)}")


def is_token_expired(token: str) -> bool:
    """
    Check if a JWT token is expired.
    
    Args:
        token: The JWT token to check
        
    Returns:
        True if token is expired, False otherwise
    """
    try:
        payload = verify_token(token)
        exp = payload.get("exp")
        
        if not exp:
            return True
        
        # Check if expiration time has passed
        exp_datetime = datetime.fromtimestamp(exp, tz=timezone.utc)
        is_expired = exp_datetime < datetime.now(timezone.utc)
        
        logger.debug(f"Token expiration check: {is_expired}")
        return is_expired
        
    except ValueError:
        # Token is invalid or expired
        return True
    except Exception as e:
        logger.error(f"Failed to check token expiration: {str(e)}", exc_info=True)
        return True


def get_token_expiration_time(token: str) -> Optional[datetime]:
    """
    Get the expiration time of a JWT token.
    
    Args:
        token: The JWT token
        
    Returns:
        Datetime object representing when the token expires, or None if invalid
    """
    try:
        payload = verify_token(token)
        exp = payload.get("exp")
        
        if not exp:
            return None
        
        exp_datetime = datetime.fromtimestamp(exp, tz=timezone.utc)
        logger.debug(f"Token expiration time: {exp_datetime}")
        return exp_datetime
        
    except Exception as e:
        logger.error(f"Failed to get token expiration time: {str(e)}", exc_info=True)
        return None
