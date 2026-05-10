"""
Resume management service for file upload, storage, and text extraction.

Provides functions for resume upload, validation, text extraction, and metadata tracking.
"""

import os
import shutil
from pathlib import Path
from typing import Optional, Tuple
from datetime import datetime
from sqlalchemy import select
from sqlmodel.ext.asyncio.session import AsyncSession
from fastapi import UploadFile
from PyPDF2 import PdfReader
from docx import Document
from app.models import User, ResumeMetadata
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ResumeError(Exception):
    """Custom exception for resume-related errors."""
    pass


class ResumeNotFoundError(Exception):
    """Custom exception for resume not found errors."""
    pass


def validate_resume_file(file: UploadFile) -> Tuple[bool, str]:
    """
    Validate resume file format and size.
    
    Args:
        file: Uploaded file
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        # Check file size
        if file.size and file.size > settings.max_resume_size_mb * 1024 * 1024:
            return False, f"File size exceeds maximum of {settings.max_resume_size_mb}MB"
        
        # Check file format
        if not file.filename:
            return False, "File name is required"
        
        file_ext = Path(file.filename).suffix.lower()
        allowed_formats = settings.allowed_resume_formats_list
        
        if file_ext not in [f".{fmt}" for fmt in allowed_formats]:
            return False, f"File format not supported. Allowed formats: {', '.join(allowed_formats)}"
        
        logger.debug(f"Resume file validation passed: {file.filename}")
        return True, ""
        
    except Exception as e:
        logger.error(f"Error validating resume file: {str(e)}", exc_info=True)
        return False, f"Error validating file: {str(e)}"


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from PDF file.
    
    Args:
        file_path: Path to PDF file
        
    Returns:
        Extracted text content
        
    Raises:
        ResumeError: If text extraction fails
    """
    try:
        text = ""
        with open(file_path, "rb") as pdf_file:
            pdf_reader = PdfReader(pdf_file)
            for page in pdf_reader.pages:
                text += page.extract_text()
        
        logger.debug(f"Text extracted from PDF: {file_path}")
        return text
        
    except Exception as e:
        logger.error(f"Failed to extract text from PDF: {str(e)}", exc_info=True)
        raise ResumeError(f"Failed to extract text from PDF: {str(e)}")


def extract_text_from_docx(file_path: str) -> str:
    """
    Extract text from DOCX file.
    
    Args:
        file_path: Path to DOCX file
        
    Returns:
        Extracted text content
        
    Raises:
        ResumeError: If text extraction fails
    """
    try:
        text = ""
        doc = Document(file_path)
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        
        logger.debug(f"Text extracted from DOCX: {file_path}")
        return text
        
    except Exception as e:
        logger.error(f"Failed to extract text from DOCX: {str(e)}", exc_info=True)
        raise ResumeError(f"Failed to extract text from DOCX: {str(e)}")


def extract_resume_text(file_path: str) -> str:
    """
    Extract text from resume file (PDF or DOCX).
    
    Args:
        file_path: Path to resume file
        
    Returns:
        Extracted text content
        
    Raises:
        ResumeError: If file format is not supported or extraction fails
    """
    try:
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == ".pdf":
            return extract_text_from_pdf(file_path)
        elif file_ext in [".docx", ".doc"]:
            return extract_text_from_docx(file_path)
        else:
            raise ResumeError(f"Unsupported file format: {file_ext}")
            
    except ResumeError:
        raise
    except Exception as e:
        logger.error(f"Failed to extract resume text: {str(e)}", exc_info=True)
        raise ResumeError(f"Failed to extract resume text: {str(e)}")


def save_resume_file(
    user_id: int,
    file: UploadFile
) -> Tuple[str, str]:
    """
    Save uploaded resume file to disk.
    
    Args:
        user_id: User ID
        file: Uploaded file
        
    Returns:
        Tuple of (file_path, file_name)
        
    Raises:
        ResumeError: If file save fails
    """
    try:
        # Create user resume directory
        user_resume_dir = Path(settings.resume_upload_dir) / str(user_id)
        user_resume_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        file_ext = Path(file.filename).suffix
        new_filename = f"resume_{timestamp}{file_ext}"
        file_path = user_resume_dir / new_filename
        
        # Save file
        with open(file_path, "wb") as f:
            content = file.file.read()
            f.write(content)
        
        logger.info(f"Resume file saved for user {user_id}: {file_path}")
        return str(file_path), new_filename
        
    except Exception as e:
        logger.error(f"Failed to save resume file: {str(e)}", exc_info=True)
        raise ResumeError(f"Failed to save resume file: {str(e)}")


async def upload_resume(
    db: AsyncSession,
    user_id: int,
    file: UploadFile
) -> ResumeMetadata:
    """
    Upload and process resume file.
    
    Args:
        db: Async database session
        user_id: User ID
        file: Uploaded file
        
    Returns:
        ResumeMetadata object
        
    Raises:
        ValueError: If user doesn't exist
        ResumeError: If upload or processing fails
    """
    try:
        # Check if user exists
        statement = select(User).where(User.id == user_id)
        result = await db.execute(statement)
        user = result.scalars().first()
        if not user:
            raise ValueError(f"User with ID {user_id} not found")
        
        # Validate file
        is_valid, error_msg = validate_resume_file(file)
        if not is_valid:
            raise ResumeError(error_msg)
        
        # Delete existing resume if present
        statement = select(ResumeMetadata).where(ResumeMetadata.user_id == user_id)
        result = await db.execute(statement)
        existing_metadata = result.scalars().first()
        if existing_metadata:
            try:
                if os.path.exists(existing_metadata.file_path):
                    os.remove(existing_metadata.file_path)
                await db.delete(existing_metadata)
                await db.commit()
                logger.info(f"Deleted existing resume for user {user_id}")
            except Exception as e:
                logger.warning(f"Failed to delete existing resume: {str(e)}")
        
        # Save file
        file_path, file_name = save_resume_file(user_id, file)
        
        # Extract text
        try:
            text_content = extract_resume_text(file_path)
        except ResumeError as e:
            logger.warning(f"Failed to extract text from resume: {str(e)}")
            text_content = ""
        
        # Create metadata record
        file_size = os.path.getsize(file_path)
        metadata = ResumeMetadata(
            user_id=user_id,
            file_path=file_path,
            file_name=file_name,
            file_size=file_size,
            embedding_status="pending"
        )
        
        db.add(metadata)
        await db.commit()
        await db.refresh(metadata)
        
        logger.info(f"Resume uploaded successfully for user {user_id}")
        return metadata
        
    except (ValueError, ResumeError):
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to upload resume: {str(e)}", exc_info=True)
        raise ResumeError(f"Failed to upload resume: {str(e)}")


async def get_resume_path(db: AsyncSession, user_id: int) -> Optional[str]:
    """
    Get the file path of a user's resume.
    
    Args:
        db: Async database session
        user_id: User ID
        
    Returns:
        File path if resume exists, None otherwise
        
    Raises:
        ResumeNotFoundError: If resume not found
    """
    try:
        statement = select(ResumeMetadata).where(ResumeMetadata.user_id == user_id)
        result = await db.execute(statement)
        metadata = result.scalars().first()
        
        if not metadata:
            raise ResumeNotFoundError(f"Resume not found for user {user_id}")
        
        logger.debug(f"Resume path retrieved for user {user_id}")
        return metadata.file_path
        
    except ResumeNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Failed to get resume path: {str(e)}", exc_info=True)
        raise ResumeNotFoundError(f"Failed to get resume path: {str(e)}")


async def get_resume_metadata(db: AsyncSession, user_id: int) -> ResumeMetadata:
    """
    Get resume metadata for a user.
    
    Args:
        db: Async database session
        user_id: User ID
        
    Returns:
        ResumeMetadata object
        
    Raises:
        ResumeNotFoundError: If resume not found
    """
    try:
        statement = select(ResumeMetadata).where(ResumeMetadata.user_id == user_id)
        result = await db.execute(statement)
        metadata = result.scalars().first()
        
        if not metadata:
            raise ResumeNotFoundError(f"Resume not found for user {user_id}")
        
        logger.debug(f"Resume metadata retrieved for user {user_id}")
        return metadata
        
    except ResumeNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Failed to get resume metadata: {str(e)}", exc_info=True)
        raise ResumeNotFoundError(f"Failed to get resume metadata: {str(e)}")


async def delete_resume(db: AsyncSession, user_id: int) -> bool:
    """
    Delete a user's resume.
    
    Args:
        db: Async database session
        user_id: User ID
        
    Returns:
        True if deletion was successful
        
    Raises:
        ResumeNotFoundError: If resume not found
    """
    try:
        statement = select(ResumeMetadata).where(ResumeMetadata.user_id == user_id)
        result = await db.execute(statement)
        metadata = result.scalars().first()
        
        if not metadata:
            raise ResumeNotFoundError(f"Resume not found for user {user_id}")
        
        # Delete file from disk
        try:
            if os.path.exists(metadata.file_path):
                os.remove(metadata.file_path)
                logger.info(f"Resume file deleted from disk: {metadata.file_path}")
        except Exception as e:
            logger.warning(f"Failed to delete resume file from disk: {str(e)}")
        
        # Delete metadata from database
        await db.delete(metadata)
        await db.commit()
        
        logger.info(f"Resume deleted for user {user_id}")
        return True
        
    except ResumeNotFoundError:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to delete resume: {str(e)}", exc_info=True)
        raise ResumeError(f"Failed to delete resume: {str(e)}")


async def update_resume_embedding_status(
    db: AsyncSession,
    user_id: int,
    status: str
) -> ResumeMetadata:
    """
    Update the embedding status of a resume.
    
    Args:
        db: Async database session
        user_id: User ID
        status: New status (pending, completed, failed)
        
    Returns:
        Updated ResumeMetadata object
        
    Raises:
        ResumeNotFoundError: If resume not found
    """
    try:
        statement = select(ResumeMetadata).where(ResumeMetadata.user_id == user_id)
        result = await db.execute(statement)
        metadata = result.scalars().first()
        
        if not metadata:
            raise ResumeNotFoundError(f"Resume not found for user {user_id}")
        
        metadata.embedding_status = status
        await db.commit()
        await db.refresh(metadata)
        
        logger.info(f"Resume embedding status updated for user {user_id}: {status}")
        return metadata
        
    except ResumeNotFoundError:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Failed to update resume embedding status: {str(e)}", exc_info=True)
        raise ResumeError(f"Failed to update resume embedding status: {str(e)}")
