"""
Pydantic schemas for request/response validation.

These schemas are used for API request/response validation and documentation.
They work alongside SQLModel for comprehensive type safety.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr, field_validator


# ============================================================================
# Authentication Schemas
# ============================================================================

class UserSignup(BaseModel):
    """User signup request schema."""
    email: EmailStr
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")
    password_confirm: str = Field(..., description="Password confirmation")
    
    @field_validator("password_confirm")
    @classmethod
    def passwords_match(cls, v: str, info) -> str:
        """Validate that passwords match."""
        if "password" in info.data and v != info.data["password"]:
            raise ValueError("Passwords do not match")
        return v


class UserLogin(BaseModel):
    """User login request schema."""
    email: EmailStr
    password: str


class RecruiterSignup(BaseModel):
    """Recruiter signup request schema."""
    email: EmailStr
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")
    password_confirm: str = Field(..., description="Password confirmation")
    company_name: str = Field(..., min_length=1, max_length=255)
    company_description: Optional[str] = Field(None, max_length=1000)
    
    @field_validator("password_confirm")
    @classmethod
    def passwords_match(cls, v: str, info) -> str:
        """Validate that passwords match."""
        if "password" in info.data and v != info.data["password"]:
            raise ValueError("Passwords do not match")
        return v


class RecruiterLogin(BaseModel):
    """Recruiter login request schema."""
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    """Authentication response schema."""
    token: str
    user_id: int
    user_type: str = Field(..., description="Either 'user' or 'recruiter'")
    email: str


# ============================================================================
# User Profile Schemas
# ============================================================================

class UserProfileCreate(BaseModel):
    """User profile creation schema."""
    name: str = Field(..., min_length=1, max_length=255)
    phone: Optional[str] = Field(None, max_length=20)
    location: Optional[str] = Field(None, max_length=255)
    skills: Optional[str] = Field(None, max_length=1000)
    experience_summary: Optional[str] = Field(None, max_length=2000)


class UserProfileUpdate(BaseModel):
    """User profile update schema."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    phone: Optional[str] = Field(None, max_length=20)
    location: Optional[str] = Field(None, max_length=255)
    skills: Optional[str] = Field(None, max_length=1000)
    experience_summary: Optional[str] = Field(None, max_length=2000)


class UserProfileResponse(BaseModel):
    """User profile response schema."""
    id: int
    user_id: int
    name: str
    phone: Optional[str]
    location: Optional[str]
    skills: Optional[str]
    experience_summary: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# Recruiter Profile Schemas
# ============================================================================

class RecruiterProfileCreate(BaseModel):
    """Recruiter profile creation schema."""
    company_name: str = Field(..., min_length=1, max_length=255)
    company_description: Optional[str] = Field(None, max_length=1000)
    industry: Optional[str] = Field(None, max_length=255)
    company_size: Optional[str] = Field(None, max_length=100)
    website: Optional[str] = Field(None, max_length=255)


class RecruiterProfileUpdate(BaseModel):
    """Recruiter profile update schema."""
    company_name: Optional[str] = Field(None, min_length=1, max_length=255)
    company_description: Optional[str] = Field(None, max_length=1000)
    industry: Optional[str] = Field(None, max_length=255)
    company_size: Optional[str] = Field(None, max_length=100)
    website: Optional[str] = Field(None, max_length=255)


class RecruiterProfileResponse(BaseModel):
    """Recruiter profile response schema."""
    id: int
    recruiter_id: int
    company_name: str
    company_description: Optional[str]
    industry: Optional[str]
    company_size: Optional[str]
    website: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# Job Schemas
# ============================================================================

class JobCreate(BaseModel):
    """Job creation schema."""
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=10, max_length=5000)
    required_skills: Optional[str] = Field(None, max_length=1000)
    experience_level: Optional[str] = Field(None, max_length=100)
    salary_range: Optional[str] = Field(None, max_length=100)
    location: str = Field(..., min_length=1, max_length=255)
    job_type: str = Field(..., min_length=1, max_length=100)


class JobUpdate(BaseModel):
    """Job update schema."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, min_length=10, max_length=5000)
    required_skills: Optional[str] = Field(None, max_length=1000)
    experience_level: Optional[str] = Field(None, max_length=100)
    salary_range: Optional[str] = Field(None, max_length=100)
    location: Optional[str] = Field(None, min_length=1, max_length=255)
    job_type: Optional[str] = Field(None, min_length=1, max_length=100)


class JobResponse(BaseModel):
    """Job response schema."""
    id: int
    recruiter_id: int
    title: str
    description: str
    required_skills: Optional[str]
    experience_level: Optional[str]
    salary_range: Optional[str]
    location: str
    job_type: str
    application_count: int
    marked_for_reembedding: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# Resume Schemas
# ============================================================================

class ResumeMetadataResponse(BaseModel):
    """Resume metadata response schema."""
    id: int
    user_id: int
    file_path: str
    file_name: str
    file_size: int
    uploaded_at: datetime
    embedding_status: str
    
    class Config:
        from_attributes = True


# ============================================================================
# Application Schemas
# ============================================================================

class ApplicationCreate(BaseModel):
    """Application creation schema."""
    job_id: int


class ApplicationResponse(BaseModel):
    """Application response schema."""
    id: int
    user_id: int
    job_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class ApplicationDetailResponse(BaseModel):
    """Application detail response schema with job information."""
    id: int
    user_id: int
    job_id: int
    created_at: datetime
    job: JobResponse


# ============================================================================
# Job Matching Schemas
# ============================================================================

class JobMatchResponse(BaseModel):
    """Job match response schema for recommendations."""
    job_id: int
    title: str
    company_name: str
    location: str
    salary_range: Optional[str]
    description: str
    similarity_score: float = Field(..., ge=0.0, le=1.0)


# ============================================================================
# Vector Sync Schemas
# ============================================================================

class SyncResponse(BaseModel):
    """Vector database sync response schema."""
    status: str = Field(..., description="Status of the sync operation (e.g., 'success', 'partial', 'failed')")
    jobs_synced: int = Field(..., description="Number of jobs successfully synced")
    errors: Optional[List[str]] = Field(None, description="List of errors encountered during sync")


# ============================================================================
# Error Schemas
# ============================================================================

class ErrorResponse(BaseModel):
    """Error response schema."""
    status_code: int
    message: str
    detail: Optional[str] = None
    errors: Optional[dict] = None
