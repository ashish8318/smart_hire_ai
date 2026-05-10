"""
SQLModel database models for Smart Hire AI.

Simple, clean models using SQLModel for both ORM and validation.
"""

from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship


# ============================================================================
# User Models
# ============================================================================

class User(SQLModel, table=True):
    """User account model."""
    
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    password_hash: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    profile: Optional["UserProfile"] = Relationship(back_populates="user")
    resumes: list["ResumeMetadata"] = Relationship(back_populates="user")
    applications: list["Application"] = Relationship(back_populates="user")


class UserProfile(SQLModel, table=True):
    """User profile information."""
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", unique=True)
    name: str
    phone: Optional[str] = None
    location: Optional[str] = None
    skills: Optional[str] = None
    experience_summary: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    user: User = Relationship(back_populates="profile")


# ============================================================================
# Recruiter Models
# ============================================================================

class Recruiter(SQLModel, table=True):
    """Recruiter account model."""
    
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    password_hash: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    profile: Optional["RecruiterProfile"] = Relationship(back_populates="recruiter")
    jobs: list["Job"] = Relationship(back_populates="recruiter")


class RecruiterProfile(SQLModel, table=True):
    """Recruiter profile information."""
    
    id: Optional[int] = Field(default=None, primary_key=True)
    recruiter_id: int = Field(foreign_key="recruiter.id", unique=True)
    company_name: str
    company_description: Optional[str] = None
    industry: Optional[str] = None
    company_size: Optional[str] = None
    website: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    recruiter: Recruiter = Relationship(back_populates="profile")


# ============================================================================
# Job Models
# ============================================================================

class Job(SQLModel, table=True):
    """Job posting model."""
    
    id: Optional[int] = Field(default=None, primary_key=True)
    recruiter_id: int = Field(foreign_key="recruiter.id", index=True)
    title: str
    description: str
    required_skills: Optional[str] = None
    experience_level: Optional[str] = None
    salary_range: Optional[str] = None
    location: str
    job_type: str
    application_count: int = Field(default=0)
    marked_for_reembedding: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    recruiter: Recruiter = Relationship(back_populates="jobs")
    applications: list["Application"] = Relationship(back_populates="job")


# ============================================================================
# Resume Models
# ============================================================================

class ResumeMetadata(SQLModel, table=True):
    """Resume file metadata."""
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", unique=True, index=True)
    file_path: str
    file_name: str
    file_size: int
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    embedding_status: str = Field(default="pending")  # pending, completed, failed
    
    # Relationships
    user: User = Relationship(back_populates="resumes")


# ============================================================================
# Application Models
# ============================================================================

class Application(SQLModel, table=True):
    """Job application model."""
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    job_id: int = Field(foreign_key="job.id", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    user: User = Relationship(back_populates="applications")
    job: Job = Relationship(back_populates="applications")
