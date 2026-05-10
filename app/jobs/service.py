"""
Job management service for job CRUD operations and application counter management.

Provides functions for creating, updating, deleting, and retrieving jobs.
"""

from typing import List, Optional
from sqlalchemy import select, desc
from sqlmodel.ext.asyncio.session import AsyncSession
from app.models import Job, Recruiter, Application
from app.utils.logger import get_logger

logger = get_logger(__name__)


class JobError(Exception):
    """Custom exception for job-related errors."""
    pass


class JobNotFoundError(Exception):
    """Custom exception for job not found errors."""
    pass


async def create_job(
    db: AsyncSession,
    recruiter_id: int,
    title: str,
    description: str,
    required_skills: Optional[str] = None,
    experience_level: Optional[str] = None,
    salary_range: Optional[str] = None,
    location: Optional[str] = None,
    job_type: Optional[str] = None
) -> Job:
    """
    Create a new job posting.
    
    Args:
        db: Async database session
        recruiter_id: Recruiter ID
        title: Job title
        description: Job description
        required_skills: Required skills
        experience_level: Experience level
        salary_range: Salary range
        location: Job location
        job_type: Job type (Full-time, Part-time, etc.)
        
    Returns:
        Created Job object
        
    Raises:
        ValueError: If recruiter doesn't exist or validation fails
    """
    try:
        # Check if recruiter exists
        statement = select(Recruiter).where(Recruiter.id == recruiter_id)
        result = await db.execute(statement)
        recruiter = result.scalars().first()
        if not recruiter:
            raise ValueError(f"Recruiter with ID {recruiter_id} not found")
        
        # Validate required fields
        if not title or not title.strip():
            raise ValueError("Job title is required")
        if not description or not description.strip():
            raise ValueError("Job description is required")
        
        # Create new job
        job = Job(
            recruiter_id=recruiter_id,
            title=title,
            description=description,
            required_skills=required_skills,
            experience_level=experience_level,
            salary_range=salary_range,
            location=location,
            job_type=job_type,
            application_count=0,
            marked_for_reembedding=True
        )
        
        db.add(job)
        await db.commit()
        await db.refresh(job)
        
        logger.info(f"Job created successfully: {job.id} by recruiter {recruiter_id}")
        return job
        
    except ValueError:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to create job: {str(e)}", exc_info=True)
        raise JobError(f"Failed to create job: {str(e)}")


async def get_job(db: AsyncSession, job_id: int) -> Job:
    """
    Get a job by ID.
    
    Args:
        db: Async database session
        job_id: Job ID
        
    Returns:
        Job object
        
    Raises:
        JobNotFoundError: If job not found
    """
    try:
        statement = select(Job).where(Job.id == job_id)
        result = await db.execute(statement)
        job = result.scalars().first()
        
        if not job:
            raise JobNotFoundError(f"Job with ID {job_id} not found")
        
        logger.debug(f"Job retrieved: {job_id}")
        return job
        
    except JobNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Failed to get job: {str(e)}", exc_info=True)
        raise JobNotFoundError(f"Failed to get job: {str(e)}")


async def get_recruiter_jobs(db: AsyncSession, recruiter_id: int) -> List[Job]:
    """
    Get all jobs created by a recruiter.
    
    Args:
        db: Async database session
        recruiter_id: Recruiter ID
        
    Returns:
        List of Job objects
    """
    try:
        statement = select(Job).where(Job.recruiter_id == recruiter_id).order_by(desc(Job.created_at))
        result = await db.execute(statement)
        jobs = result.scalars().all()
        
        logger.debug(f"Retrieved {len(jobs)} jobs for recruiter {recruiter_id}")
        return jobs
        
    except Exception as e:
        logger.error(f"Failed to get recruiter jobs: {str(e)}", exc_info=True)
        raise JobError(f"Failed to get recruiter jobs: {str(e)}")


async def update_job(
    db: AsyncSession,
    job_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    required_skills: Optional[str] = None,
    experience_level: Optional[str] = None,
    salary_range: Optional[str] = None,
    location: Optional[str] = None,
    job_type: Optional[str] = None
) -> Job:
    """
    Update a job posting.
    
    Args:
        db: Async database session
        job_id: Job ID
        title: Job title
        description: Job description
        required_skills: Required skills
        experience_level: Experience level
        salary_range: Salary range
        location: Job location
        job_type: Job type
        
    Returns:
        Updated Job object
        
    Raises:
        JobNotFoundError: If job not found
    """
    try:
        statement = select(Job).where(Job.id == job_id)
        result = await db.execute(statement)
        job = result.scalars().first()
        
        if not job:
            raise JobNotFoundError(f"Job with ID {job_id} not found")
        
        # Track if description or skills changed (for re-embedding)
        description_changed = description is not None and description != job.description
        skills_changed = required_skills is not None and required_skills != job.required_skills
        
        # Update fields if provided
        if title is not None:
            job.title = title
        if description is not None:
            job.description = description
        if required_skills is not None:
            job.required_skills = required_skills
        if experience_level is not None:
            job.experience_level = experience_level
        if salary_range is not None:
            job.salary_range = salary_range
        if location is not None:
            job.location = location
        if job_type is not None:
            job.job_type = job_type
        
        # Mark for re-embedding if description or skills changed
        if description_changed or skills_changed:
            job.marked_for_reembedding = True
        
        await db.commit()
        await db.refresh(job)
        
        logger.info(f"Job updated successfully: {job_id}")
        return job
        
    except JobNotFoundError:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to update job: {str(e)}", exc_info=True)
        raise JobError(f"Failed to update job: {str(e)}")


async def delete_job(db: AsyncSession, job_id: int) -> bool:
    """
    Delete a job posting.
    
    Args:
        db: Async database session
        job_id: Job ID
        
    Returns:
        True if deletion was successful
        
    Raises:
        JobNotFoundError: If job not found
    """
    try:
        statement = select(Job).where(Job.id == job_id)
        result = await db.execute(statement)
        job = result.scalars().first()
        
        if not job:
            raise JobNotFoundError(f"Job with ID {job_id} not found")
        
        # Delete associated applications
        statement = select(Application).where(Application.job_id == job_id)
        result = await db.execute(statement)
        applications = result.scalars().all()
        for app in applications:
            await db.delete(app)
        
        # Delete job
        await db.delete(job)
        await db.commit()
        
        logger.info(f"Job deleted successfully: {job_id}")
        return True
        
    except JobNotFoundError:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to delete job: {str(e)}", exc_info=True)
        raise JobError(f"Failed to delete job: {str(e)}")


async def increment_application_count(db: AsyncSession, job_id: int) -> int:
    """
    Increment the application counter for a job.
    
    Args:
        db: Async database session
        job_id: Job ID
        
    Returns:
        New application count
        
    Raises:
        JobNotFoundError: If job not found
    """
    try:
        statement = select(Job).where(Job.id == job_id)
        result = await db.execute(statement)
        job = result.scalars().first()
        
        if not job:
            raise JobNotFoundError(f"Job with ID {job_id} not found")
        
        job.application_count += 1
        await db.commit()
        await db.refresh(job)
        
        logger.debug(f"Application count incremented for job {job_id}: {job.application_count}")
        return job.application_count
        
    except JobNotFoundError:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to increment application count: {str(e)}", exc_info=True)
        raise JobError(f"Failed to increment application count: {str(e)}")


async def get_application_count(db: AsyncSession, job_id: int) -> int:
    """
    Get the application count for a job.
    
    Args:
        db: Async database session
        job_id: Job ID
        
    Returns:
        Application count
        
    Raises:
        JobNotFoundError: If job not found
    """
    try:
        statement = select(Job).where(Job.id == job_id)
        result = await db.execute(statement)
        job = result.scalars().first()
        
        if not job:
            raise JobNotFoundError(f"Job with ID {job_id} not found")
        
        logger.debug(f"Application count retrieved for job {job_id}: {job.application_count}")
        return job.application_count
        
    except JobNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Failed to get application count: {str(e)}", exc_info=True)
        raise JobError(f"Failed to get application count: {str(e)}")


async def mark_for_reembedding(db: AsyncSession, job_id: int) -> Job:
    """
    Mark a job for re-embedding in the vector database.
    
    Args:
        db: Async database session
        job_id: Job ID
        
    Returns:
        Updated Job object
        
    Raises:
        JobNotFoundError: If job not found
    """
    try:
        statement = select(Job).where(Job.id == job_id)
        result = await db.execute(statement)
        job = result.scalars().first()
        
        if not job:
            raise JobNotFoundError(f"Job with ID {job_id} not found")
        
        job.marked_for_reembedding = True
        await db.commit()
        await db.refresh(job)
        
        logger.debug(f"Job marked for re-embedding: {job_id}")
        return job
        
    except JobNotFoundError:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to mark job for re-embedding: {str(e)}", exc_info=True)
        raise JobError(f"Failed to mark job for re-embedding: {str(e)}")


async def get_jobs_pending_embedding(db: AsyncSession) -> List[Job]:
    """
    Get all jobs marked for embedding.
    
    Args:
        db: Async database session
        
    Returns:
        List of Job objects marked for embedding
    """
    try:
        statement = select(Job).where(Job.marked_for_reembedding == True)
        result = await db.execute(statement)
        jobs = result.scalars().all()
        
        logger.debug(f"Retrieved {len(jobs)} jobs pending embedding")
        return jobs
        
    except Exception as e:
        logger.error(f"Failed to get jobs pending embedding: {str(e)}", exc_info=True)
        raise JobError(f"Failed to get jobs pending embedding: {str(e)}")


async def clear_reembedding_flag(db: AsyncSession, job_id: int) -> Job:
    """
    Clear the re-embedding flag for a job.
    
    Args:
        db: Async database session
        job_id: Job ID
        
    Returns:
        Updated Job object
        
    Raises:
        JobNotFoundError: If job not found
    """
    try:
        statement = select(Job).where(Job.id == job_id)
        result = await db.execute(statement)
        job = result.scalars().first()
        
        if not job:
            raise JobNotFoundError(f"Job with ID {job_id} not found")
        
        job.marked_for_reembedding = False
        await db.commit()
        await db.refresh(job)
        
        logger.debug(f"Re-embedding flag cleared for job {job_id}")
        return job
        
    except JobNotFoundError:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to clear re-embedding flag: {str(e)}", exc_info=True)
        raise JobError(f"Failed to clear re-embedding flag: {str(e)}")
