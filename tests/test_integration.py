"""
Integration tests for Smart Hire AI core functionality.

Tests complete workflows including user signup, profile creation, job posting, and applications.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.models import Base
from app.auth.service import signup_user, login_user, signup_recruiter, login_recruiter
from app.profiles.service import create_user_profile, get_user_profile, create_recruiter_profile, get_recruiter_profile
from app.jobs.service import create_job, get_job, get_recruiter_jobs, update_job, delete_job
from app.applications.service import create_application, get_user_applications, get_job_applications, check_existing_application


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def db():
    """Create an in-memory SQLite database for testing."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    yield db
    db.close()


# ============================================================================
# User Workflow Tests
# ============================================================================

def test_user_complete_workflow(db: Session):
    """Test complete user workflow: signup, profile creation, login."""
    # Signup
    email = "user@example.com"
    password = "TestPassword123!"
    
    user, token = signup_user(
        db=db,
        email=email,
        password=password,
        password_confirm=password
    )
    
    assert user.id is not None
    assert user.email == email
    assert token is not None
    
    # Create profile
    profile = create_user_profile(
        db=db,
        user_id=user.id,
        name="John Doe",
        phone="555-1234",
        location="New York",
        skills="Python, JavaScript, SQL",
        experience_summary="5 years of software development"
    )
    
    assert profile.user_id == user.id
    assert profile.name == "John Doe"
    
    # Get profile
    retrieved_profile = get_user_profile(db=db, user_id=user.id)
    assert retrieved_profile.id == profile.id
    assert retrieved_profile.name == "John Doe"
    
    # Login
    logged_in_user, login_token = login_user(
        db=db,
        email=email,
        password=password
    )
    
    assert logged_in_user.id == user.id
    assert login_token is not None


# ============================================================================
# Recruiter Workflow Tests
# ============================================================================

def test_recruiter_complete_workflow(db: Session):
    """Test complete recruiter workflow: signup, profile creation, job posting."""
    # Signup
    email = "recruiter@example.com"
    password = "TestPassword123!"
    company_name = "Tech Corp"
    
    recruiter, token = signup_recruiter(
        db=db,
        email=email,
        password=password,
        password_confirm=password,
        company_name=company_name,
        company_description="A leading tech company"
    )
    
    assert recruiter.id is not None
    assert recruiter.email == email
    assert token is not None
    
    # Get profile (created during signup)
    profile = get_recruiter_profile(db=db, recruiter_id=recruiter.id)
    assert profile.company_name == company_name
    
    # Create job
    job = create_job(
        db=db,
        recruiter_id=recruiter.id,
        title="Senior Python Developer",
        description="We are looking for a senior Python developer",
        required_skills="Python, Django, PostgreSQL",
        experience_level="Senior",
        salary_range="$100k-$150k",
        location="New York",
        job_type="Full-time"
    )
    
    assert job.id is not None
    assert job.recruiter_id == recruiter.id
    assert job.title == "Senior Python Developer"
    assert job.application_count == 0
    
    # Get job
    retrieved_job = get_job(db=db, job_id=job.id)
    assert retrieved_job.id == job.id
    
    # Get recruiter jobs
    jobs = get_recruiter_jobs(db=db, recruiter_id=recruiter.id)
    assert len(jobs) == 1
    assert jobs[0].id == job.id
    
    # Update job
    updated_job = update_job(
        db=db,
        job_id=job.id,
        title="Senior Python Developer (Updated)"
    )
    assert updated_job.title == "Senior Python Developer (Updated)"
    
    # Login
    logged_in_recruiter, login_token = login_recruiter(
        db=db,
        email=email,
        password=password
    )
    
    assert logged_in_recruiter.id == recruiter.id
    assert login_token is not None


# ============================================================================
# Application Workflow Tests
# ============================================================================

def test_application_workflow(db: Session):
    """Test complete application workflow: user applies for job, recruiter views applications."""
    # Create user
    user, _ = signup_user(
        db=db,
        email="user@example.com",
        password="TestPassword123!",
        password_confirm="TestPassword123!"
    )
    
    # Create recruiter and job
    recruiter, _ = signup_recruiter(
        db=db,
        email="recruiter@example.com",
        password="TestPassword123!",
        password_confirm="TestPassword123!",
        company_name="Tech Corp"
    )
    
    job = create_job(
        db=db,
        recruiter_id=recruiter.id,
        title="Python Developer",
        description="Looking for a Python developer"
    )
    
    # User applies for job
    application = create_application(
        db=db,
        user_id=user.id,
        job_id=job.id
    )
    
    assert application.user_id == user.id
    assert application.job_id == job.id
    
    # Check application counter incremented
    updated_job = get_job(db=db, job_id=job.id)
    assert updated_job.application_count == 1
    
    # Check for duplicate application
    assert check_existing_application(db=db, user_id=user.id, job_id=job.id) is True
    
    # Get user applications
    user_apps = get_user_applications(db=db, user_id=user.id)
    assert len(user_apps) == 1
    assert user_apps[0].job_id == job.id
    
    # Get job applications
    job_apps = get_job_applications(db=db, job_id=job.id)
    assert len(job_apps) == 1
    assert job_apps[0].user_id == user.id


# ============================================================================
# Multiple Applications Tests
# ============================================================================

def test_multiple_applications(db: Session):
    """Test multiple users applying for the same job."""
    # Create recruiter and job
    recruiter, _ = signup_recruiter(
        db=db,
        email="recruiter@example.com",
        password="TestPassword123!",
        password_confirm="TestPassword123!",
        company_name="Tech Corp"
    )
    
    job = create_job(
        db=db,
        recruiter_id=recruiter.id,
        title="Python Developer",
        description="Looking for a Python developer"
    )
    
    # Create multiple users and have them apply
    for i in range(3):
        user, _ = signup_user(
            db=db,
            email=f"user{i}@example.com",
            password="TestPassword123!",
            password_confirm="TestPassword123!"
        )
        
        application = create_application(
            db=db,
            user_id=user.id,
            job_id=job.id
        )
        
        assert application.user_id == user.id
    
    # Check job application counter
    updated_job = get_job(db=db, job_id=job.id)
    assert updated_job.application_count == 3
    
    # Get all applications for job
    job_apps = get_job_applications(db=db, job_id=job.id)
    assert len(job_apps) == 3


# ============================================================================
# Job Deletion Tests
# ============================================================================

def test_job_deletion_cascades_applications(db: Session):
    """Test that deleting a job also deletes associated applications."""
    # Create user and recruiter
    user, _ = signup_user(
        db=db,
        email="user@example.com",
        password="TestPassword123!",
        password_confirm="TestPassword123!"
    )
    
    recruiter, _ = signup_recruiter(
        db=db,
        email="recruiter@example.com",
        password="TestPassword123!",
        password_confirm="TestPassword123!",
        company_name="Tech Corp"
    )
    
    # Create job and application
    job = create_job(
        db=db,
        recruiter_id=recruiter.id,
        title="Python Developer",
        description="Looking for a Python developer"
    )
    
    application = create_application(
        db=db,
        user_id=user.id,
        job_id=job.id
    )
    
    assert application.id is not None
    
    # Delete job
    delete_job(db=db, job_id=job.id)
    
    # Verify job is deleted
    from app.jobs.service import JobNotFoundError
    with pytest.raises(JobNotFoundError):
        get_job(db=db, job_id=job.id)
    
    # Verify applications are deleted
    job_apps = get_job_applications(db=db, job_id=job.id)
    assert len(job_apps) == 0
