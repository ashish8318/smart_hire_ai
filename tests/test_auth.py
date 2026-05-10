"""
Unit tests for authentication service.

Tests user and recruiter signup, login, and credential verification.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.models import Base, User, Recruiter
from app.auth.service import (
    signup_user,
    login_user,
    signup_recruiter,
    login_recruiter,
    AuthenticationError,
    DuplicateEmailError,
)
from app.utils.security import hash_password, verify_password, validate_password_simple
from app.utils.jwt_utils import verify_token, get_user_id_from_token, get_user_type_from_token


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
# Password Hashing Tests
# ============================================================================

def test_hash_password():
    """Test password hashing."""
    password = "TestPassword123!"
    hashed = hash_password(password)
    
    assert hashed != password
    assert len(hashed) > 0
    assert isinstance(hashed, str)


def test_verify_password_correct():
    """Test password verification with correct password."""
    password = "TestPassword123!"
    hashed = hash_password(password)
    
    assert verify_password(password, hashed) is True


def test_verify_password_incorrect():
    """Test password verification with incorrect password."""
    password = "TestPassword123!"
    wrong_password = "WrongPassword123!"
    hashed = hash_password(password)
    
    assert verify_password(wrong_password, hashed) is False


def test_validate_password_simple_valid():
    """Test simple password validation with valid password."""
    password = "ValidPassword123"
    is_valid, error_msg = validate_password_simple(password)
    
    assert is_valid is True
    assert error_msg == ""


def test_validate_password_simple_too_short():
    """Test simple password validation with short password."""
    password = "Short1"
    is_valid, error_msg = validate_password_simple(password)
    
    assert is_valid is False
    assert "at least" in error_msg.lower()


# ============================================================================
# User Signup Tests
# ============================================================================

def test_user_signup_success(db: Session):
    """Test successful user signup."""
    email = "test@example.com"
    password = "TestPassword123!"
    
    user, token = signup_user(
        db=db,
        email=email,
        password=password,
        password_confirm=password
    )
    
    assert user.id is not None
    assert user.email == email
    assert user.password_hash != password
    assert token is not None
    
    # Verify token
    payload = verify_token(token)
    assert payload["user_id"] == user.id
    assert payload["user_type"] == "user"


def test_user_signup_password_mismatch(db: Session):
    """Test user signup with mismatched passwords."""
    email = "test@example.com"
    password = "TestPassword123!"
    wrong_confirm = "WrongPassword123!"
    
    with pytest.raises(ValueError, match="do not match"):
        signup_user(
            db=db,
            email=email,
            password=password,
            password_confirm=wrong_confirm
        )


def test_user_signup_duplicate_email(db: Session):
    """Test user signup with duplicate email."""
    email = "test@example.com"
    password = "TestPassword123!"
    
    # First signup
    signup_user(
        db=db,
        email=email,
        password=password,
        password_confirm=password
    )
    
    # Second signup with same email
    with pytest.raises(DuplicateEmailError):
        signup_user(
            db=db,
            email=email,
            password=password,
            password_confirm=password
        )


def test_user_signup_short_password(db: Session):
    """Test user signup with short password."""
    email = "test@example.com"
    password = "Short1"
    
    with pytest.raises(ValueError, match="at least"):
        signup_user(
            db=db,
            email=email,
            password=password,
            password_confirm=password
        )


# ============================================================================
# User Login Tests
# ============================================================================

def test_user_login_success(db: Session):
    """Test successful user login."""
    email = "test@example.com"
    password = "TestPassword123!"
    
    # Signup first
    signup_user(
        db=db,
        email=email,
        password=password,
        password_confirm=password
    )
    
    # Login
    user, token = login_user(
        db=db,
        email=email,
        password=password
    )
    
    assert user.email == email
    assert token is not None
    
    # Verify token
    payload = verify_token(token)
    assert payload["user_id"] == user.id
    assert payload["user_type"] == "user"


def test_user_login_wrong_password(db: Session):
    """Test user login with wrong password."""
    email = "test@example.com"
    password = "TestPassword123!"
    wrong_password = "WrongPassword123!"
    
    # Signup first
    signup_user(
        db=db,
        email=email,
        password=password,
        password_confirm=password
    )
    
    # Login with wrong password
    with pytest.raises(AuthenticationError):
        login_user(
            db=db,
            email=email,
            password=wrong_password
        )


def test_user_login_nonexistent_email(db: Session):
    """Test user login with non-existent email."""
    with pytest.raises(AuthenticationError):
        login_user(
            db=db,
            email="nonexistent@example.com",
            password="SomePassword123!"
        )


# ============================================================================
# Recruiter Signup Tests
# ============================================================================

def test_recruiter_signup_success(db: Session):
    """Test successful recruiter signup."""
    email = "recruiter@example.com"
    password = "TestPassword123!"
    company_name = "Test Company"
    
    recruiter, token = signup_recruiter(
        db=db,
        email=email,
        password=password,
        password_confirm=password,
        company_name=company_name
    )
    
    assert recruiter.id is not None
    assert recruiter.email == email
    assert recruiter.password_hash != password
    assert token is not None
    
    # Verify token
    payload = verify_token(token)
    assert payload["user_id"] == recruiter.id
    assert payload["user_type"] == "recruiter"
    
    # Verify profile was created
    assert recruiter.profile is not None
    assert recruiter.profile.company_name == company_name


def test_recruiter_signup_duplicate_email(db: Session):
    """Test recruiter signup with duplicate email."""
    email = "recruiter@example.com"
    password = "TestPassword123!"
    company_name = "Test Company"
    
    # First signup
    signup_recruiter(
        db=db,
        email=email,
        password=password,
        password_confirm=password,
        company_name=company_name
    )
    
    # Second signup with same email
    with pytest.raises(DuplicateEmailError):
        signup_recruiter(
            db=db,
            email=email,
            password=password,
            password_confirm=password,
            company_name=company_name
        )


def test_recruiter_signup_missing_company_name(db: Session):
    """Test recruiter signup with missing company name."""
    email = "recruiter@example.com"
    password = "TestPassword123!"
    
    with pytest.raises(ValueError, match="Company name"):
        signup_recruiter(
            db=db,
            email=email,
            password=password,
            password_confirm=password,
            company_name=""
        )


# ============================================================================
# Recruiter Login Tests
# ============================================================================

def test_recruiter_login_success(db: Session):
    """Test successful recruiter login."""
    email = "recruiter@example.com"
    password = "TestPassword123!"
    company_name = "Test Company"
    
    # Signup first
    signup_recruiter(
        db=db,
        email=email,
        password=password,
        password_confirm=password,
        company_name=company_name
    )
    
    # Login
    recruiter, token = login_recruiter(
        db=db,
        email=email,
        password=password
    )
    
    assert recruiter.email == email
    assert token is not None
    
    # Verify token
    payload = verify_token(token)
    assert payload["user_id"] == recruiter.id
    assert payload["user_type"] == "recruiter"


def test_recruiter_login_wrong_password(db: Session):
    """Test recruiter login with wrong password."""
    email = "recruiter@example.com"
    password = "TestPassword123!"
    wrong_password = "WrongPassword123!"
    company_name = "Test Company"
    
    # Signup first
    signup_recruiter(
        db=db,
        email=email,
        password=password,
        password_confirm=password,
        company_name=company_name
    )
    
    # Login with wrong password
    with pytest.raises(AuthenticationError):
        login_recruiter(
            db=db,
            email=email,
            password=wrong_password
        )


def test_recruiter_login_nonexistent_email(db: Session):
    """Test recruiter login with non-existent email."""
    with pytest.raises(AuthenticationError):
        login_recruiter(
            db=db,
            email="nonexistent@example.com",
            password="SomePassword123!"
        )
