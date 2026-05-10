"""
Authentication dependencies for FastAPI endpoints.

Provides dependency injection for current user and recruiter authentication.
"""

from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from starlette.requests import Request
from sqlalchemy import select
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import get_db
from app.models import User, Recruiter
from app.utils.jwt_utils import verify_token, get_user_type_from_token
from app.utils.logger import get_logger

logger = get_logger(__name__)

security = HTTPBearer()


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Get the current authenticated user from JWT token.
    
    Args:
        request: HTTP request
        db: Async database session
        
    Returns:
        User object if authentication is successful
        
    Raises:
        HTTPException: If token is invalid or user not found
    """
    try:
        # Get token from Authorization header
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing or invalid authorization header"
            )
        
        token = auth_header.split(" ")[1]
        
        # Verify token
        payload = verify_token(token)
        user_id = payload.get("user_id")
        user_type = payload.get("user_type")
        
        if not user_id or user_type != "user":
            logger.warning("Invalid token: not a user token")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        
        # Get user from database
        statement = select(User).where(User.id == user_id)
        result = await db.execute(statement)
        user = result.scalars().first()
        if not user:
            logger.warning(f"User not found: {user_id}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        logger.debug(f"Current user authenticated: {user.email}")
        return user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to authenticate user: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )


async def get_current_recruiter(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> Recruiter:
    """
    Get the current authenticated recruiter from JWT token.
    
    Args:
        request: HTTP request
        db: Async database session
        
    Returns:
        Recruiter object if authentication is successful
        
    Raises:
        HTTPException: If token is invalid or recruiter not found
    """
    try:
        # Get token from Authorization header
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing or invalid authorization header"
            )
        
        token = auth_header.split(" ")[1]
        
        # Verify token
        payload = verify_token(token)
        user_id = payload.get("user_id")
        user_type = payload.get("user_type")
        
        if not user_id or user_type != "recruiter":
            logger.warning("Invalid token: not a recruiter token")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        
        # Get recruiter from database
        statement = select(Recruiter).where(Recruiter.id == user_id)
        result = await db.execute(statement)
        recruiter = result.scalars().first()
        if not recruiter:
            logger.warning(f"Recruiter not found: {user_id}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Recruiter not found"
            )
        
        logger.debug(f"Current recruiter authenticated: {recruiter.email}")
        return recruiter
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to authenticate recruiter: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )


async def get_current_user_optional(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """
    Get the current authenticated user from JWT token (optional).
    
    Returns None if no token is provided, raises exception if token is invalid.
    
    Args:
        request: HTTP request
        db: Async database session
        
    Returns:
        User object if authentication is successful, None if no token provided
        
    Raises:
        HTTPException: If token is invalid
    """
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        return None
    
    try:
        if not auth_header.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authorization header format"
            )
        
        token = auth_header.split(" ")[1]
        
        # Verify token
        payload = verify_token(token)
        user_id = payload.get("user_id")
        user_type = payload.get("user_type")
        
        if not user_id or user_type != "user":
            logger.warning("Invalid token: not a user token")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        
        # Get user from database
        statement = select(User).where(User.id == user_id)
        result = await db.execute(statement)
        user = result.scalars().first()
        if not user:
            logger.warning(f"User not found: {user_id}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        logger.debug(f"Current user authenticated: {user.email}")
        return user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to authenticate user: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
