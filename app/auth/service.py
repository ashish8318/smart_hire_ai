"""
Authentication service for user and recruiter authentication.

Provides functions for user signup, login, and credential verification.
"""

from typing import Optional, Tuple
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlmodel.ext.asyncio.session import AsyncSession
from app.models import User, Recruiter, RecruiterProfile
from app.utils.security import hash_password, verify_password, validate_password_simple
from app.utils.jwt_utils import create_access_token
from app.utils.logger import get_logger
from app.schemas import AuthResponse

logger = get_logger(__name__)


class AuthenticationError(Exception):
    """Custom exception for authentication errors."""
    pass


class DuplicateEmailError(Exception):
    """Custom exception for duplicate email errors."""
    pass


async def signup_user(
    db: AsyncSession,
    email: str,
    password: str,
    password_confirm: str
) -> Tuple[User, str]:
    """
    Create a new user account.
    
    Args:
        db: Async database session
        email: User email address
        password: User password
        password_confirm: Password confirmation
        
    Returns:
        Tuple of (User object, JWT token)
        
    Raises:
        ValueError: If validation fails
        DuplicateEmailError: If email already exists
        AuthenticationError: If signup fails
    """
    try:
        # Validate email format (basic check)
        if not email or "@" not in email:
            raise ValueError("Invalid email format")
        
        # Validate passwords match
        if password != password_confirm:
            raise ValueError("Passwords do not match")
        
        # Validate password strength
        is_valid, error_msg = validate_password_simple(password)
        if not is_valid:
            raise ValueError(error_msg)
        
        # Check if email already exists
        statement = select(User).where(User.email == email)
        result = await db.execute(statement)
        existing_user = result.scalars().first()
        if existing_user:
            logger.warning(f"Signup attempt with existing email: {email}")
            raise DuplicateEmailError(f"Email {email} is already registered")
        
        # Hash password
        password_hash = hash_password(password)
        
        # Create new user
        new_user = User(
            email=email,
            password_hash=password_hash
        )
        
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)
        
        logger.info(f"User created successfully: {email}")
        
        # Generate JWT token
        token = create_access_token({
            "user_id": new_user.id,
            "user_type": "user",
            "email": new_user.email
        })
        
        return new_user, token
        
    except (ValueError, DuplicateEmailError, AuthenticationError):
        raise
    except IntegrityError:
        await db.rollback()
        logger.error(f"Database integrity error during user signup: {email}")
        raise DuplicateEmailError(f"Email {email} is already registered")
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to create user account: {str(e)}", exc_info=True)
        raise AuthenticationError(f"Failed to create user account: {str(e)}")


async def login_user(
    db: AsyncSession,
    email: str,
    password: str
) -> Tuple[User, str]:
    """
    Authenticate a user and return JWT token.
    
    Args:
        db: Async database session
        email: User email address
        password: User password
        
    Returns:
        Tuple of (User object, JWT token)
        
    Raises:
        ValueError: If email or password is invalid
        AuthenticationError: If authentication fails
    """
    try:
        # Validate inputs
        if not email or not password:
            raise ValueError("Email and password are required")
        
        # Find user by email
        statement = select(User).where(User.email == email)
        result = await db.execute(statement)
        user = result.scalars().first()
        if not user:
            logger.warning(f"Login attempt with non-existent email: {email}")
            raise AuthenticationError("Invalid email or password")
        
        # Verify password
        if not verify_password(password, user.password_hash):
            logger.warning(f"Failed login attempt for user: {email}")
            raise AuthenticationError("Invalid email or password")
        
        logger.info(f"User logged in successfully: {email}")
        
        # Generate JWT token
        token = create_access_token({
            "user_id": user.id,
            "user_type": "user",
            "email": user.email
        })
        
        return user, token
        
    except (ValueError, AuthenticationError):
        raise
    except Exception as e:
        logger.error(f"Failed to authenticate user: {str(e)}", exc_info=True)
        raise AuthenticationError(f"Failed to authenticate user: {str(e)}")


async def signup_recruiter(
    db: AsyncSession,
    email: str,
    password: str,
    password_confirm: str,
    company_name: str,
    company_description: Optional[str] = None
) -> Tuple[Recruiter, str]:
    """
    Create a new recruiter account.
    
    Args:
        db: Async database session
        email: Recruiter email address
        password: Recruiter password
        password_confirm: Password confirmation
        company_name: Company name
        company_description: Optional company description
        
    Returns:
        Tuple of (Recruiter object, JWT token)
        
    Raises:
        ValueError: If validation fails
        DuplicateEmailError: If email already exists
        AuthenticationError: If signup fails
    """
    try:
        # Validate email format (basic check)
        if not email or "@" not in email:
            raise ValueError("Invalid email format")
        
        # Validate passwords match
        if password != password_confirm:
            raise ValueError("Passwords do not match")
        
        # Validate password strength
        is_valid, error_msg = validate_password_simple(password)
        if not is_valid:
            raise ValueError(error_msg)
        
        # Validate company name
        if not company_name or not company_name.strip():
            raise ValueError("Company name is required")
        
        # Check if email already exists
        statement = select(Recruiter).where(Recruiter.email == email)
        result = await db.execute(statement)
        existing_recruiter = result.scalars().first()
        if existing_recruiter:
            logger.warning(f"Recruiter signup attempt with existing email: {email}")
            raise DuplicateEmailError(f"Email {email} is already registered")
        
        # Hash password
        password_hash = hash_password(password)
        
        # Create new recruiter
        new_recruiter = Recruiter(
            email=email,
            password_hash=password_hash
        )
        
        db.add(new_recruiter)
        await db.flush()  # Flush to get the recruiter ID
        
        # Create recruiter profile
        profile = RecruiterProfile(
            recruiter_id=new_recruiter.id,
            company_name=company_name,
            company_description=company_description
        )
        
        db.add(profile)
        await db.commit()
        await db.refresh(new_recruiter)
        
        logger.info(f"Recruiter created successfully: {email}")
        
        # Generate JWT token
        token = create_access_token({
            "user_id": new_recruiter.id,
            "user_type": "recruiter",
            "email": new_recruiter.email
        })
        
        return new_recruiter, token
        
    except (ValueError, DuplicateEmailError, AuthenticationError):
        raise
    except IntegrityError:
        await db.rollback()
        logger.error(f"Database integrity error during recruiter signup: {email}")
        raise DuplicateEmailError(f"Email {email} is already registered")
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to create recruiter account: {str(e)}", exc_info=True)
        raise AuthenticationError(f"Failed to create recruiter account: {str(e)}")


async def login_recruiter(
    db: AsyncSession,
    email: str,
    password: str
) -> Tuple[Recruiter, str]:
    """
    Authenticate a recruiter and return JWT token.
    
    Args:
        db: Async database session
        email: Recruiter email address
        password: Recruiter password
        
    Returns:
        Tuple of (Recruiter object, JWT token)
        
    Raises:
        ValueError: If email or password is invalid
        AuthenticationError: If authentication fails
    """
    try:
        # Validate inputs
        if not email or not password:
            raise ValueError("Email and password are required")
        
        # Find recruiter by email
        statement = select(Recruiter).where(Recruiter.email == email)
        result = await db.execute(statement)
        recruiter = result.scalars().first()
        if not recruiter:
            logger.warning(f"Login attempt with non-existent recruiter email: {email}")
            raise AuthenticationError("Invalid email or password")
        
        # Verify password
        if not verify_password(password, recruiter.password_hash):
            logger.warning(f"Failed login attempt for recruiter: {email}")
            raise AuthenticationError("Invalid email or password")
        
        logger.info(f"Recruiter logged in successfully: {email}")
        
        # Generate JWT token
        token = create_access_token({
            "user_id": recruiter.id,
            "user_type": "recruiter",
            "email": recruiter.email
        })
        
        return recruiter, token
        
    except (ValueError, AuthenticationError):
        raise
    except Exception as e:
        logger.error(f"Failed to authenticate recruiter: {str(e)}", exc_info=True)
        raise AuthenticationError(f"Failed to authenticate recruiter: {str(e)}")
