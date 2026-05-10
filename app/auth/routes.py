"""
Authentication API routes.

Provides endpoints for user and recruiter signup and login.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import get_db
from app.schemas import (
    UserSignup,
    UserLogin,
    RecruiterSignup,
    RecruiterLogin,
    AuthResponse,
    ErrorResponse,
)
from app.auth.service import (
    signup_user,
    login_user,
    signup_recruiter,
    login_recruiter,
    AuthenticationError,
    DuplicateEmailError,
)
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api/auth", tags=["authentication"])


@router.post(
    "/user/signup",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error"},
        409: {"model": ErrorResponse, "description": "Email already registered"},
    }
)
async def user_signup(
    request: UserSignup,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new user account.
    
    Args:
        request: User signup request with email, password, and password_confirm
        db: Database session
        
    Returns:
        AuthResponse with JWT token and user information
        
    Raises:
        HTTPException: If validation fails or email already exists
    """
    try:
        user, token = await signup_user(
            db=db,
            email=request.email,
            password=request.password,
            password_confirm=request.password_confirm
        )
        
        return AuthResponse(
            token=token,
            user_id=user.id,
            user_type="user",
            email=user.email
        )
        
    except DuplicateEmailError as e:
        logger.warning(f"Duplicate email signup attempt: {request.email}")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except ValueError as e:
        logger.warning(f"Validation error in user signup: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except AuthenticationError as e:
        logger.error(f"Authentication error in user signup: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in user signup: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user account"
        )


@router.post(
    "/user/login",
    response_model=AuthResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid credentials"},
    }
)
async def user_login(
    request: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    """
    Authenticate a user and return JWT token.
    
    Args:
        request: User login request with email and password
        db: Database session
        
    Returns:
        AuthResponse with JWT token and user information
        
    Raises:
        HTTPException: If authentication fails
    """
    try:
        user, token = await login_user(
            db=db,
            email=request.email,
            password=request.password
        )
        
        return AuthResponse(
            token=token,
            user_id=user.id,
            user_type="user",
            email=user.email
        )
        
    except AuthenticationError as e:
        logger.warning(f"Failed user login attempt: {request.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    except ValueError as e:
        logger.warning(f"Validation error in user login: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in user login: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to authenticate user"
        )


@router.post(
    "/recruiter/signup",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error"},
        409: {"model": ErrorResponse, "description": "Email already registered"},
    }
)
async def recruiter_signup(
    request: RecruiterSignup,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new recruiter account.
    
    Args:
        request: Recruiter signup request with email, password, company_name, and company_description
        db: Database session
        
    Returns:
        AuthResponse with JWT token and recruiter information
        
    Raises:
        HTTPException: If validation fails or email already exists
    """
    try:
        recruiter, token = await signup_recruiter(
            db=db,
            email=request.email,
            password=request.password,
            password_confirm=request.password_confirm,
            company_name=request.company_name,
            company_description=request.company_description
        )
        
        return AuthResponse(
            token=token,
            user_id=recruiter.id,
            user_type="recruiter",
            email=recruiter.email
        )
        
    except DuplicateEmailError as e:
        logger.warning(f"Duplicate email recruiter signup attempt: {request.email}")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except ValueError as e:
        logger.warning(f"Validation error in recruiter signup: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except AuthenticationError as e:
        logger.error(f"Authentication error in recruiter signup: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in recruiter signup: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create recruiter account"
        )


@router.post(
    "/recruiter/login",
    response_model=AuthResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid credentials"},
    }
)
async def recruiter_login(
    request: RecruiterLogin,
    db: AsyncSession = Depends(get_db)
):
    """
    Authenticate a recruiter and return JWT token.
    
    Args:
        request: Recruiter login request with email and password
        db: Database session
        
    Returns:
        AuthResponse with JWT token and recruiter information
        
    Raises:
        HTTPException: If authentication fails
    """
    try:
        recruiter, token = await login_recruiter(
            db=db,
            email=request.email,
            password=request.password
        )
        
        return AuthResponse(
            token=token,
            user_id=recruiter.id,
            user_type="recruiter",
            email=recruiter.email
        )
        
    except AuthenticationError as e:
        logger.warning(f"Failed recruiter login attempt: {request.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    except ValueError as e:
        logger.warning(f"Validation error in recruiter login: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in recruiter login: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to authenticate recruiter"
        )
