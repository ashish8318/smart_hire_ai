"""
Application management API routes.

Provides endpoints for job application submission and retrieval.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import get_db
from app.models import User, Recruiter
from app.auth.dependencies import get_current_user, get_current_recruiter
from app.schemas import ApplicationCreate, ApplicationResponse, ApplicationDetailResponse, ErrorResponse, JobResponse
from app.applications.service import (
    create_application,
    get_user_applications,
    get_job_applications,
    check_existing_application,
    ApplicationError,
    ApplicationNotFoundError,
    DuplicateApplicationError,
)
from app.jobs.service import get_job, JobNotFoundError
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api", tags=["applications"])


@router.post(
    "/user/applications",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error or duplicate application"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Job not found"},
    }
)
async def create_application_endpoint(
    request: ApplicationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Submit a job application.
    
    Args:
        request: Application creation request with job_id
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Created ApplicationResponse
        
    Raises:
        HTTPException: If validation fails, job not found, or duplicate application
    """
    try:
        # Check if job exists
        try:
            await get_job(db=db, job_id=request.job_id)
        except JobNotFoundError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job with ID {request.job_id} not found"
            )
        
        # Create application
        application = await create_application(
            db=db,
            user_id=current_user.id,
            job_id=request.job_id
        )
        
        return ApplicationResponse.model_validate(application)
        
    except HTTPException:
        raise
    except DuplicateApplicationError as e:
        logger.warning(f"Duplicate application attempt: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already applied for this job"
        )
    except ValueError as e:
        logger.warning(f"Validation error in create application: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except ApplicationError as e:
        logger.error(f"Application creation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in create application: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit application"
        )


@router.get(
    "/user/applications",
    response_model=List[ApplicationDetailResponse],
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    }
)
async def get_user_applications_endpoint(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all applications submitted by the current user.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        List of ApplicationDetailResponse objects
        
    Raises:
        HTTPException: If retrieval fails
    """
    try:
        applications = await get_user_applications(db=db, user_id=current_user.id)
        
        # Build detailed responses with job information
        responses = []
        for app in applications:
            job = await get_job(db=db, job_id=app.job_id)
            responses.append(
                ApplicationDetailResponse(
                    id=app.id,
                    user_id=app.user_id,
                    job_id=app.job_id,
                    created_at=app.created_at,
                    job=JobResponse.model_validate(job)
                )
            )
        
        return responses
        
    except ApplicationError as e:
        logger.error(f"Application retrieval error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in get user applications: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get applications"
        )


@router.get(
    "/recruiter/jobs/{job_id}/applications",
    response_model=List[ApplicationResponse],
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        403: {"model": ErrorResponse, "description": "Forbidden"},
        404: {"model": ErrorResponse, "description": "Job not found"},
    }
)
async def get_job_applications_endpoint(
    job_id: int,
    current_recruiter: Recruiter = Depends(get_current_recruiter),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all applications for a specific job.
    
    Args:
        job_id: Job ID
        current_recruiter: Current authenticated recruiter
        db: Database session
        
    Returns:
        List of ApplicationResponse objects
        
    Raises:
        HTTPException: If job not found, doesn't belong to recruiter, or retrieval fails
    """
    try:
        # Check if job exists and belongs to recruiter
        try:
            job = await get_job(db=db, job_id=job_id)
        except JobNotFoundError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job with ID {job_id} not found"
            )
        
        if job.recruiter_id != current_recruiter.id:
            logger.warning(f"Unauthorized access to job {job_id} applications by recruiter {current_recruiter.id}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to view applications for this job"
            )
        
        # Get applications
        applications = await get_job_applications(db=db, job_id=job_id)
        return [ApplicationResponse.model_validate(app) for app in applications]
        
    except HTTPException:
        raise
    except ApplicationError as e:
        logger.error(f"Application retrieval error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in get job applications: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get applications"
        )
