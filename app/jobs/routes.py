"""
Job management API routes.

Provides endpoints for job CRUD operations and management.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import get_db
from app.models import Recruiter, User
from app.auth.dependencies import get_current_recruiter, get_current_user
from app.schemas import JobCreate, JobUpdate, JobResponse, ErrorResponse, SyncResponse, JobMatchResponse
from app.jobs.service import (
    create_job,
    get_job,
    get_recruiter_jobs,
    update_job,
    delete_job,
    JobError,
    JobNotFoundError,
)
from app.matching.service import get_job_recommendations
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api", tags=["jobs"])


@router.post(
    "/recruiter/jobs",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    }
)
async def create_job_endpoint(
    request: JobCreate,
    current_recruiter: Recruiter = Depends(get_current_recruiter),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new job posting.
    
    Args:
        request: Job creation request
        current_recruiter: Current authenticated recruiter
        db: Database session
        
    Returns:
        Created JobResponse
        
    Raises:
        HTTPException: If validation fails or creation fails
    """
    try:
        job = await create_job(
            db=db,
            recruiter_id=current_recruiter.id,
            title=request.title,
            description=request.description,
            required_skills=request.required_skills,
            experience_level=request.experience_level,
            salary_range=request.salary_range,
            location=request.location,
            job_type=request.job_type
        )
        
        return JobResponse.model_validate(job)
        
    except ValueError as e:
        logger.warning(f"Validation error in create job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except JobError as e:
        logger.error(f"Job creation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in create job: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create job"
        )


@router.get(
    "/recruiter/jobs",
    response_model=List[JobResponse],
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    }
)
async def get_recruiter_jobs_endpoint(
    current_recruiter: Recruiter = Depends(get_current_recruiter),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all jobs created by the current recruiter.
    
    Args:
        current_recruiter: Current authenticated recruiter
        db: Database session
        
    Returns:
        List of JobResponse objects
        
    Raises:
        HTTPException: If retrieval fails
    """
    try:
        jobs = await get_recruiter_jobs(db=db, recruiter_id=current_recruiter.id)
        return [JobResponse.model_validate(job) for job in jobs]
        
    except JobError as e:
        logger.error(f"Job retrieval error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in get recruiter jobs: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get jobs"
        )


@router.get(
    "/recruiter/jobs/{job_id}",
    response_model=JobResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Job not found"},
    }
)
async def get_job_endpoint(
    job_id: int,
    current_recruiter: Recruiter = Depends(get_current_recruiter),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific job by ID.
    
    Args:
        job_id: Job ID
        current_recruiter: Current authenticated recruiter
        db: Database session
        
    Returns:
        JobResponse
        
    Raises:
        HTTPException: If job not found or doesn't belong to recruiter
    """
    try:
        job = await get_job(db=db, job_id=job_id)
        
        # Check if job belongs to current recruiter
        if job.recruiter_id != current_recruiter.id:
            logger.warning(f"Unauthorized access to job {job_id} by recruiter {current_recruiter.id}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this job"
            )
        
        return JobResponse.model_validate(job)
        
    except HTTPException:
        raise
    except JobNotFoundError as e:
        logger.warning(f"Job not found: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in get job: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get job"
        )


@router.put(
    "/recruiter/jobs/{job_id}",
    response_model=JobResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Job not found"},
    }
)
async def update_job_endpoint(
    job_id: int,
    request: JobUpdate,
    current_recruiter: Recruiter = Depends(get_current_recruiter),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a job posting.
    
    Args:
        job_id: Job ID
        request: Job update request
        current_recruiter: Current authenticated recruiter
        db: Database session
        
    Returns:
        Updated JobResponse
        
    Raises:
        HTTPException: If validation fails, job not found, or update fails
    """
    try:
        # Get job first to check ownership
        job = await get_job(db=db, job_id=job_id)
        
        if job.recruiter_id != current_recruiter.id:
            logger.warning(f"Unauthorized update to job {job_id} by recruiter {current_recruiter.id}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to update this job"
            )
        
        # Update job
        updated_job = await update_job(
            db=db,
            job_id=job_id,
            title=request.title,
            description=request.description,
            required_skills=request.required_skills,
            experience_level=request.experience_level,
            salary_range=request.salary_range,
            location=request.location,
            job_type=request.job_type
        )
        
        return JobResponse.model_validate(updated_job)
        
    except HTTPException:
        raise
    except JobNotFoundError as e:
        logger.warning(f"Job not found: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except JobError as e:
        logger.error(f"Job update error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in update job: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update job"
        )


@router.delete(
    "/recruiter/jobs/{job_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Job not found"},
    }
)
async def delete_job_endpoint(
    job_id: int,
    current_recruiter: Recruiter = Depends(get_current_recruiter),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a job posting.
    
    Args:
        job_id: Job ID
        current_recruiter: Current authenticated recruiter
        db: Database session
        
    Raises:
        HTTPException: If job not found, doesn't belong to recruiter, or deletion fails
    """
    try:
        # Get job first to check ownership
        job = await get_job(db=db, job_id=job_id)
        
        if job.recruiter_id != current_recruiter.id:
            logger.warning(f"Unauthorized deletion of job {job_id} by recruiter {current_recruiter.id}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to delete this job"
            )
        
        # Delete job
        await delete_job(db=db, job_id=job_id)
        
    except HTTPException:
        raise
    except JobNotFoundError as e:
        logger.warning(f"Job not found: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except JobError as e:
        logger.error(f"Job deletion error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in delete job: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete job"
        )


@router.post(
    "/recruiter/sync-vector-db",
    response_model=SyncResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Sync failed"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    }
)
async def sync_vector_db_endpoint(
    current_recruiter: Recruiter = Depends(get_current_recruiter),
    db: AsyncSession = Depends(get_db)
):
    """
    Synchronize pending jobs to the vector database.
    
    Generates embeddings for all jobs marked for re-embedding and stores them
    in ChromaDB. Returns a summary of the sync operation including the number
    of jobs synced and any errors encountered.
    
    Args:
        current_recruiter: Current authenticated recruiter
        db: Database session
        
    Returns:
        SyncResponse with status, jobs_synced count, and any errors
        
    Raises:
        HTTPException: If sync operation fails
    """
    try:
        # Import here to avoid circular imports
        from app.embeddings.vector_sync_service import sync_pending_jobs
        
        logger.info(f"Starting vector sync for recruiter {current_recruiter.id}")
        
        # Sync pending jobs for the recruiter
        result = sync_pending_jobs(current_recruiter.id)
        
        logger.info(
            f"Vector sync completed for recruiter {current_recruiter.id}. "
            f"Status: {result['status']}, Jobs synced: {result['jobs_synced']}"
        )
        
        return SyncResponse(
            status=result["status"],
            jobs_synced=result["jobs_synced"],
            errors=result.get("errors")
        )
        
    except ValueError as e:
        logger.warning(f"Validation error in sync vector db: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in sync vector db: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to sync vector database"
        )



@router.get(
    "/user/jobs/recommendations",
    response_model=List[JobMatchResponse],
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    }
)
async def get_job_recommendations_endpoint(
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get personalized job recommendations for the current user.

    Retrieves the user's resume embeddings and performs semantic similarity search
    against all job embeddings in ChromaDB. Returns the top matching jobs ranked
    by similarity score, excluding jobs the user has already applied to.

    If the user has not uploaded a resume or resume embeddings are not available,
    returns an empty list.

    Args:
        limit: Maximum number of recommendations to return (default: 10, max: 100)
        current_user: Current authenticated user
        db: Database session

    Returns:
        List of JobMatchResponse objects containing:
        - job_id: Unique identifier for the job
        - title: Job title
        - company_name: Company name (from recruiter profile)
        - location: Job location
        - salary_range: Salary range
        - description: Job description
        - similarity_score: Cosine similarity score (0-1)

    Raises:
        HTTPException: If recommendations retrieval fails
    """
    try:
        # Validate limit parameter
        if not isinstance(limit, int) or limit <= 0 or limit > 100:
            raise ValueError("Limit must be a positive integer between 1 and 100")

        logger.info(
            f"Getting job recommendations for user {current_user.id} with limit {limit}"
        )

        # Get job recommendations from matching service
        recommendations = get_job_recommendations(
            user_id=current_user.id,
            limit=limit
        )

        if not recommendations:
            logger.info(f"No job recommendations found for user {current_user.id}")
            return []

        # Enrich recommendations with company information
        from app.models import Recruiter as RecruiterModel
        from sqlalchemy import select
        enriched_recommendations = []

        for job_info in recommendations:
            try:
                # Get recruiter profile for company name
                statement = select(RecruiterModel).where(RecruiterModel.id == job_info["recruiter_id"])
                result = await db.execute(statement)
                recruiter = result.scalars().first()

                company_name = "Unknown Company"
                if recruiter and recruiter.profile:
                    company_name = recruiter.profile.company_name

                enriched_recommendations.append(
                    JobMatchResponse(
                        job_id=job_info["job_id"],
                        title=job_info["title"],
                        company_name=company_name,
                        location=job_info["location"],
                        salary_range=job_info["salary_range"],
                        description=job_info["description"],
                        similarity_score=job_info["similarity_score"],
                    )
                )
            except Exception as e:
                logger.warning(
                    f"Failed to enrich job recommendation {job_info.get('job_id')}: {str(e)}"
                )
                # Still include the recommendation even if enrichment fails
                enriched_recommendations.append(
                    JobMatchResponse(
                        job_id=job_info["job_id"],
                        title=job_info["title"],
                        company_name="Unknown Company",
                        location=job_info["location"],
                        salary_range=job_info["salary_range"],
                        description=job_info["description"],
                        similarity_score=job_info["similarity_score"],
                    )
                )

        logger.info(
            f"Generated {len(enriched_recommendations)} job recommendations for user {current_user.id}"
        )

        return enriched_recommendations

    except ValueError as e:
        logger.warning(f"Validation error in get recommendations: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(
            f"Failed to get job recommendations for user {current_user.id}: {str(e)}",
            exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get job recommendations"
        )
