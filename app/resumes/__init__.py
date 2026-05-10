"""
Resume management module for Smart Hire AI.

Provides resume upload, storage, text extraction, and metadata tracking services.
"""

from app.resumes.service import (
    upload_resume,
    get_resume_path,
    get_resume_metadata,
    delete_resume,
    extract_resume_text,
    validate_resume_file,
    ResumeError,
    ResumeNotFoundError,
)

from app.resumes.routes import router

__all__ = [
    "upload_resume",
    "get_resume_path",
    "get_resume_metadata",
    "delete_resume",
    "extract_resume_text",
    "validate_resume_file",
    "ResumeError",
    "ResumeNotFoundError",
    "router",
]

