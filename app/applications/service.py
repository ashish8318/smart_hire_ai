"""
Application management service for job applications.

Provides functions for creating, retrieving, and managing job applications.
"""

from typing import List, Optional
from sqlalchemy import select, desc
from sqlmodel.ext.asyncio.session import AsyncSession
from app.models import Application, User, Job
from app.jobs.service import increment_application_count
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ApplicationError(Exception):
    """Custom exception for application-related errors."""
    pass


class ApplicationNotFoundError(Exception):
    """Custom exception for application not found errors."""
    pass


class DuplicateApplicationError(Exception):
    """Custom exception for duplicate application errors."""
    pass


async def check_existing_application(db: AsyncSession, user_id: int, job_id: int) -> bool:
    """
    Check if a user has already applied for a job.
    
    Args:
        db: Async database session
        user_id: User ID
        job_id: Job ID
        
    Returns:
        True if application exists, False otherwise
    """
    try:
        statement = select(Application).where(
            Application.user_id == user_id,
            Application.job_id == job_id
        )
        result = await db.execute(statement)
        application = result.scalars().first()
        
        exists = application is not None
        logger.debug(f"Checked existing application for user {user_id}, job {job_id}: {exists}")
        return exists
        
    except Exception as e:
        logger.error(f"Failed to check existing application: {str(e)}", exc_info=True)
        raise ApplicationError(f"Failed to check existing application: {str(e)}")


async def create_application(db: AsyncSession, user_id: int, job_id: int) -> Application:
    """
    Create a new job application.
    
    Args:
        db: Async database session
        user_id: User ID
        job_id: Job ID
        
    Returns:
        Created Application object
        
    Raises:
        ValueError: If user or job doesn't exist
        DuplicateApplicationError: If application already exists
    """
    try:
        # Check if user exists
        statement = select(User).where(User.id == user_id)
        result = await db.execute(statement)
        user = result.scalars().first()
        if not user:
            raise ValueError(f"User with ID {user_id} not found")
        
        # Check if job exists
        statement = select(Job).where(Job.id == job_id)
        result = await db.execute(statement)
        job = result.scalars().first()
        if not job:
            raise ValueError(f"Job with ID {job_id} not found")
        
        # Check for duplicate application
        if await check_existing_application(db=db, user_id=user_id, job_id=job_id):
            raise DuplicateApplicationError(
                f"User {user_id} has already applied for job {job_id}"
            )
        
        # Create new application
        application = Application(
            user_id=user_id,
            job_id=job_id
        )
        
        db.add(application)
        await db.flush()  # Flush to get the application ID
        
        # Increment job application counter
        await increment_application_count(db=db, job_id=job_id)
        
        await db.commit()
        await db.refresh(application)
        
        logger.info(f"Application created: user {user_id} applied for job {job_id}")
        return application
        
    except (ValueError, DuplicateApplicationError):
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to create application: {str(e)}", exc_info=True)
        raise ApplicationError(f"Failed to create application: {str(e)}")


async def get_user_applications(db: AsyncSession, user_id: int) -> List[Application]:
    """
    Get all applications submitted by a user.
    
    Args:
        db: Async database session
        user_id: User ID
        
    Returns:
        List of Application objects
    """
    try:
        statement = select(Application).where(Application.user_id == user_id).order_by(desc(Application.created_at))
        result = await db.execute(statement)
        applications = result.scalars().all()
        
        logger.debug(f"Retrieved {len(applications)} applications for user {user_id}")
        return applications
        
    except Exception as e:
        logger.error(f"Failed to get user applications: {str(e)}", exc_info=True)
        raise ApplicationError(f"Failed to get user applications: {str(e)}")


async def get_job_applications(db: AsyncSession, job_id: int) -> List[Application]:
    """
    Get all applications for a specific job.
    
    Args:
        db: Async database session
        job_id: Job ID
        
    Returns:
        List of Application objects
    """
    try:
        statement = select(Application).where(Application.job_id == job_id).order_by(desc(Application.created_at))
        result = await db.execute(statement)
        applications = result.scalars().all()
        
        logger.debug(f"Retrieved {len(applications)} applications for job {job_id}")
        return applications
        
    except Exception as e:
        logger.error(f"Failed to get job applications: {str(e)}", exc_info=True)
        raise ApplicationError(f"Failed to get job applications: {str(e)}")


async def get_application(db: AsyncSession, application_id: int) -> Application:
    """
    Get a specific application by ID.
    
    Args:
        db: Async database session
        application_id: Application ID
        
    Returns:
        Application object
        
    Raises:
        ApplicationNotFoundError: If application not found
    """
    try:
        statement = select(Application).where(Application.id == application_id)
        result = await db.execute(statement)
        application = result.scalars().first()
        
        if not application:
            raise ApplicationNotFoundError(f"Application with ID {application_id} not found")
        
        logger.debug(f"Application retrieved: {application_id}")
        return application
        
    except ApplicationNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Failed to get application: {str(e)}", exc_info=True)
        raise ApplicationNotFoundError(f"Failed to get application: {str(e)}")


async def get_application_count(db: AsyncSession, job_id: int) -> int:
    """
    Get the number of applications for a job.
    
    Args:
        db: Async database session
        job_id: Job ID
        
    Returns:
        Number of applications
    """
    try:
        statement = select(Application).where(Application.job_id == job_id)
        result = await db.execute(statement)
        applications = result.scalars().all()
        count = len(applications)
        
        logger.debug(f"Application count for job {job_id}: {count}")
        return count
        
    except Exception as e:
        logger.error(f"Failed to get application count: {str(e)}", exc_info=True)
        raise ApplicationError(f"Failed to get application count: {str(e)}")
