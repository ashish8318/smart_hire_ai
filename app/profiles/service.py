"""
Profile management service for users and recruiters.

Provides functions for creating, updating, and retrieving user and recruiter profiles.
"""

from typing import Optional
from sqlalchemy import select
from sqlmodel.ext.asyncio.session import AsyncSession
from app.models import User, UserProfile, Recruiter, RecruiterProfile
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ProfileNotFoundError(Exception):
    """Custom exception for profile not found errors."""
    pass


# ============================================================================
# User Profile Functions
# ============================================================================

async def create_user_profile(
    db: AsyncSession,
    user_id: int,
    name: Optional[str] = None,
    phone: Optional[str] = None,
    location: Optional[str] = None,
    skills: Optional[str] = None,
    experience_summary: Optional[str] = None
) -> UserProfile:
    """
    Create a new user profile.
    
    Args:
        db: Async database session
        user_id: User ID
        name: User full name
        phone: User phone number
        location: User location
        skills: User skills
        experience_summary: User experience summary
        
    Returns:
        Created UserProfile object
        
    Raises:
        ValueError: If user doesn't exist
    """
    try:
        # Check if user exists
        statement = select(User).where(User.id == user_id)
        result = await db.execute(statement)
        user = result.scalars().first()
        if not user:
            raise ValueError(f"User with ID {user_id} not found")
        
        # Check if profile already exists
        statement = select(UserProfile).where(UserProfile.user_id == user_id)
        result = await db.execute(statement)
        existing_profile = result.scalars().first()
        if existing_profile:
            raise ValueError(f"Profile already exists for user {user_id}")
        
        # Create new profile
        profile = UserProfile(
            user_id=user_id,
            name=name,
            phone=phone,
            location=location,
            skills=skills,
            experience_summary=experience_summary
        )
        
        db.add(profile)
        await db.commit()
        await db.refresh(profile)
        
        logger.info(f"User profile created for user {user_id}")
        return profile
        
    except ValueError:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to create user profile: {str(e)}", exc_info=True)
        raise ValueError(f"Failed to create user profile: {str(e)}")


async def get_user_profile(db: AsyncSession, user_id: int) -> UserProfile:
    """
    Get a user profile by user ID.
    
    Args:
        db: Async database session
        user_id: User ID
        
    Returns:
        UserProfile object
        
    Raises:
        ProfileNotFoundError: If profile not found
    """
    try:
        statement = select(UserProfile).where(UserProfile.user_id == user_id)
        result = await db.execute(statement)
        profile = result.scalars().first()
        
        if not profile:
            raise ProfileNotFoundError(f"Profile not found for user {user_id}")
        
        logger.debug(f"User profile retrieved for user {user_id}")
        return profile
        
    except ProfileNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Failed to get user profile: {str(e)}", exc_info=True)
        raise ProfileNotFoundError(f"Failed to get user profile: {str(e)}")


async def update_user_profile(
    db: AsyncSession,
    user_id: int,
    name: Optional[str] = None,
    phone: Optional[str] = None,
    location: Optional[str] = None,
    skills: Optional[str] = None,
    experience_summary: Optional[str] = None
) -> UserProfile:
    """
    Update a user profile.
    
    Args:
        db: Async database session
        user_id: User ID
        name: User full name
        phone: User phone number
        location: User location
        skills: User skills
        experience_summary: User experience summary
        
    Returns:
        Updated UserProfile object
        
    Raises:
        ProfileNotFoundError: If profile not found
    """
    try:
        statement = select(UserProfile).where(UserProfile.user_id == user_id)
        result = await db.execute(statement)
        profile = result.scalars().first()
        
        if not profile:
            raise ProfileNotFoundError(f"Profile not found for user {user_id}")
        
        # Update fields if provided
        if name is not None:
            profile.name = name
        if phone is not None:
            profile.phone = phone
        if location is not None:
            profile.location = location
        if skills is not None:
            profile.skills = skills
        if experience_summary is not None:
            profile.experience_summary = experience_summary
        
        await db.commit()
        await db.refresh(profile)
        
        logger.info(f"User profile updated for user {user_id}")
        return profile
        
    except ProfileNotFoundError:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to update user profile: {str(e)}", exc_info=True)
        raise ValueError(f"Failed to update user profile: {str(e)}")


# ============================================================================
# Recruiter Profile Functions
# ============================================================================

async def create_recruiter_profile(
    db: AsyncSession,
    recruiter_id: int,
    company_name: str,
    company_description: Optional[str] = None,
    industry: Optional[str] = None,
    company_size: Optional[str] = None,
    website: Optional[str] = None
) -> RecruiterProfile:
    """
    Create a new recruiter profile.
    
    Args:
        db: Async database session
        recruiter_id: Recruiter ID
        company_name: Company name
        company_description: Company description
        industry: Industry
        company_size: Company size
        website: Company website
        
    Returns:
        Created RecruiterProfile object
        
    Raises:
        ValueError: If recruiter doesn't exist or profile already exists
    """
    try:
        # Check if recruiter exists
        statement = select(Recruiter).where(Recruiter.id == recruiter_id)
        result = await db.execute(statement)
        recruiter = result.scalars().first()
        if not recruiter:
            raise ValueError(f"Recruiter with ID {recruiter_id} not found")
        
        # Check if profile already exists
        statement = select(RecruiterProfile).where(RecruiterProfile.recruiter_id == recruiter_id)
        result = await db.execute(statement)
        existing_profile = result.scalars().first()
        if existing_profile:
            raise ValueError(f"Profile already exists for recruiter {recruiter_id}")
        
        # Create new profile
        profile = RecruiterProfile(
            recruiter_id=recruiter_id,
            company_name=company_name,
            company_description=company_description,
            industry=industry,
            company_size=company_size,
            website=website
        )
        
        db.add(profile)
        await db.commit()
        await db.refresh(profile)
        
        logger.info(f"Recruiter profile created for recruiter {recruiter_id}")
        return profile
        
    except ValueError:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to create recruiter profile: {str(e)}", exc_info=True)
        raise ValueError(f"Failed to create recruiter profile: {str(e)}")


async def get_recruiter_profile(db: AsyncSession, recruiter_id: int) -> RecruiterProfile:
    """
    Get a recruiter profile by recruiter ID.
    
    Args:
        db: Async database session
        recruiter_id: Recruiter ID
        
    Returns:
        RecruiterProfile object
        
    Raises:
        ProfileNotFoundError: If profile not found
    """
    try:
        statement = select(RecruiterProfile).where(RecruiterProfile.recruiter_id == recruiter_id)
        result = await db.execute(statement)
        profile = result.scalars().first()
        
        if not profile:
            raise ProfileNotFoundError(f"Profile not found for recruiter {recruiter_id}")
        
        logger.debug(f"Recruiter profile retrieved for recruiter {recruiter_id}")
        return profile
        
    except ProfileNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Failed to get recruiter profile: {str(e)}", exc_info=True)
        raise ProfileNotFoundError(f"Failed to get recruiter profile: {str(e)}")


async def update_recruiter_profile(
    db: AsyncSession,
    recruiter_id: int,
    company_name: Optional[str] = None,
    company_description: Optional[str] = None,
    industry: Optional[str] = None,
    company_size: Optional[str] = None,
    website: Optional[str] = None
) -> RecruiterProfile:
    """
    Update a recruiter profile.
    
    Args:
        db: Async database session
        recruiter_id: Recruiter ID
        company_name: Company name
        company_description: Company description
        industry: Industry
        company_size: Company size
        website: Company website
        
    Returns:
        Updated RecruiterProfile object
        
    Raises:
        ProfileNotFoundError: If profile not found
    """
    try:
        statement = select(RecruiterProfile).where(RecruiterProfile.recruiter_id == recruiter_id)
        result = await db.execute(statement)
        profile = result.scalars().first()
        
        if not profile:
            raise ProfileNotFoundError(f"Profile not found for recruiter {recruiter_id}")
        
        # Update fields if provided
        if company_name is not None:
            profile.company_name = company_name
        if company_description is not None:
            profile.company_description = company_description
        if industry is not None:
            profile.industry = industry
        if company_size is not None:
            profile.company_size = company_size
        if website is not None:
            profile.website = website
        
        await db.commit()
        await db.refresh(profile)
        
        logger.info(f"Recruiter profile updated for recruiter {recruiter_id}")
        return profile
        
    except ProfileNotFoundError:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to update recruiter profile: {str(e)}", exc_info=True)
        raise ValueError(f"Failed to update recruiter profile: {str(e)}")
