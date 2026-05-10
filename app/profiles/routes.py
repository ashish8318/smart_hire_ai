"""
Profile management API routes.

Provides endpoints for user and recruiter profile management.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import get_db
from app.models import User, Recruiter
from app.auth.dependencies import get_current_user, get_current_recruiter
from app.schemas import (
    UserProfileCreate,
    UserProfileUpdate,
    UserProfileResponse,
    RecruiterProfileCreate,
    RecruiterProfileUpdate,
    RecruiterProfileResponse,
    ErrorResponse,
)
from app.profiles.service import (
    create_user_profile,
    get_user_profile,
    update_user_profile,
    create_recruiter_profile,
    get_recruiter_profile,
    update_recruiter_profile,
    ProfileNotFoundError,
)
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api", tags=["profiles"])


# ============================================================================
# User Profile Endpoints
# ============================================================================

@router.post(
    "/user/profile",
    response_model=UserProfileResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    }
)
async def create_user_profile_endpoint(
    request: UserProfileCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a user profile.
    
    Args:
        request: User profile creation request
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Created UserProfileResponse
        
    Raises:
        HTTPException: If validation fails or profile already exists
    """
    try:
        profile = await create_user_profile(
            db=db,
            user_id=current_user.id,
            name=request.name,
            phone=request.phone,
            location=request.location,
            skills=request.skills,
            experience_summary=request.experience_summary
        )
        
        return UserProfileResponse.model_validate(profile)
        
    except ValueError as e:
        logger.warning(f"Validation error in create user profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in create user profile: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user profile"
        )


@router.get(
    "/user/profile",
    response_model=UserProfileResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Profile not found"},
    }
)
async def get_user_profile_endpoint(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get the current user's profile.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        UserProfileResponse
        
    Raises:
        HTTPException: If profile not found
    """
    try:
        profile = await get_user_profile(db=db, user_id=current_user.id)
        return UserProfileResponse.model_validate(profile)
        
    except ProfileNotFoundError as e:
        logger.warning(f"Profile not found: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in get user profile: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user profile"
        )


@router.put(
    "/user/profile",
    response_model=UserProfileResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Profile not found"},
    }
)
async def update_user_profile_endpoint(
    request: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update the current user's profile.
    
    Args:
        request: User profile update request
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Updated UserProfileResponse
        
    Raises:
        HTTPException: If validation fails or profile not found
    """
    try:
        profile = await update_user_profile(
            db=db,
            user_id=current_user.id,
            name=request.name,
            phone=request.phone,
            location=request.location,
            skills=request.skills,
            experience_summary=request.experience_summary
        )
        
        return UserProfileResponse.model_validate(profile)
        
    except ProfileNotFoundError as e:
        logger.warning(f"Profile not found: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except ValueError as e:
        logger.warning(f"Validation error in update user profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in update user profile: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update user profile"
        )


# ============================================================================
# Recruiter Profile Endpoints
# ============================================================================

@router.post(
    "/recruiter/profile",
    response_model=RecruiterProfileResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    }
)
async def create_recruiter_profile_endpoint(
    request: RecruiterProfileCreate,
    current_recruiter: Recruiter = Depends(get_current_recruiter),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a recruiter profile.
    
    Args:
        request: Recruiter profile creation request
        current_recruiter: Current authenticated recruiter
        db: Database session
        
    Returns:
        Created RecruiterProfileResponse
        
    Raises:
        HTTPException: If validation fails or profile already exists
    """
    try:
        profile = await create_recruiter_profile(
            db=db,
            recruiter_id=current_recruiter.id,
            company_name=request.company_name,
            company_description=request.company_description,
            industry=request.industry,
            company_size=request.company_size,
            website=request.website
        )
        
        return RecruiterProfileResponse.model_validate(profile)
        
    except ValueError as e:
        logger.warning(f"Validation error in create recruiter profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in create recruiter profile: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create recruiter profile"
        )


@router.get(
    "/recruiter/profile",
    response_model=RecruiterProfileResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Profile not found"},
    }
)
async def get_recruiter_profile_endpoint(
    current_recruiter: Recruiter = Depends(get_current_recruiter),
    db: AsyncSession = Depends(get_db)
):
    """
    Get the current recruiter's profile.
    
    Args:
        current_recruiter: Current authenticated recruiter
        db: Database session
        
    Returns:
        RecruiterProfileResponse
        
    Raises:
        HTTPException: If profile not found
    """
    try:
        profile = await get_recruiter_profile(db=db, recruiter_id=current_recruiter.id)
        return RecruiterProfileResponse.model_validate(profile)
        
    except ProfileNotFoundError as e:
        logger.warning(f"Profile not found: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in get recruiter profile: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get recruiter profile"
        )


@router.put(
    "/recruiter/profile",
    response_model=RecruiterProfileResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Profile not found"},
    }
)
async def update_recruiter_profile_endpoint(
    request: RecruiterProfileUpdate,
    current_recruiter: Recruiter = Depends(get_current_recruiter),
    db: AsyncSession = Depends(get_db)
):
    """
    Update the current recruiter's profile.
    
    Args:
        request: Recruiter profile update request
        current_recruiter: Current authenticated recruiter
        db: Database session
        
    Returns:
        Updated RecruiterProfileResponse
        
    Raises:
        HTTPException: If validation fails or profile not found
    """
    try:
        profile = await update_recruiter_profile(
            db=db,
            recruiter_id=current_recruiter.id,
            company_name=request.company_name,
            company_description=request.company_description,
            industry=request.industry,
            company_size=request.company_size,
            website=request.website
        )
        
        return RecruiterProfileResponse.model_validate(profile)
        
    except ProfileNotFoundError as e:
        logger.warning(f"Profile not found: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except ValueError as e:
        logger.warning(f"Validation error in update recruiter profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in update recruiter profile: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update recruiter profile"
        )
