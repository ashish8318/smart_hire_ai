"""
Resume management API routes.

Provides endpoints for resume upload, retrieval, and deletion.
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import get_db
from app.models import User
from app.auth.dependencies import get_current_user
from app.schemas import ResumeMetadataResponse, ErrorResponse
from app.resumes.service import (
    upload_resume,
    get_resume_metadata,
    delete_resume,
    ResumeError,
    ResumeNotFoundError,
)
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api/user", tags=["resumes"])


@router.post(
    "/resume/upload",
    response_model=ResumeMetadataResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    }
)
async def upload_resume_endpoint(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload a resume file.
    
    Args:
        file: Resume file (PDF or DOCX)
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        ResumeMetadataResponse with file information
        
    Raises:
        HTTPException: If validation fails or upload fails
    """
    try:
        metadata = await upload_resume(
            db=db,
            user_id=current_user.id,
            file=file
        )
        
        return ResumeMetadataResponse.model_validate(metadata)
        
    except ResumeError as e:
        logger.warning(f"Resume upload error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except ValueError as e:
        logger.warning(f"Validation error in resume upload: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in resume upload: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload resume"
        )


@router.get(
    "/resume",
    response_model=ResumeMetadataResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Resume not found"},
    }
)
async def get_resume_endpoint(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get the current user's resume metadata.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        ResumeMetadataResponse
        
    Raises:
        HTTPException: If resume not found
    """
    try:
        metadata = await get_resume_metadata(db=db, user_id=current_user.id)
        return ResumeMetadataResponse.model_validate(metadata)
        
    except ResumeNotFoundError as e:
        logger.warning(f"Resume not found: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in get resume: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get resume"
        )


@router.delete(
    "/resume",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Resume not found"},
    }
)
async def delete_resume_endpoint(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete the current user's resume.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Raises:
        HTTPException: If resume not found or deletion fails
    """
    try:
        await delete_resume(db=db, user_id=current_user.id)
        
    except ResumeNotFoundError as e:
        logger.warning(f"Resume not found: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except ResumeError as e:
        logger.error(f"Resume deletion error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in delete resume: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete resume"
        )
