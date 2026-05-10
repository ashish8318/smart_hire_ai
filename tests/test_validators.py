"""
Tests for input validators.

Tests email, password, file, and job field validators.
"""

import pytest
from app.utils.validators import (
    validate_email,
    validate_password_strength,
    validate_file_format,
    validate_file_size,
    validate_job_title,
    validate_job_description,
    validate_job_fields,
    validate_user_id,
    validate_job_id,
    MAX_RESUME_SIZE_BYTES,
)


class TestEmailValidator:
    """Tests for email validation."""

    def test_valid_email(self):
        """Test valid email addresses."""
        valid_emails = [
            "user@example.com",
            "john.doe@company.co.uk",
            "test+tag@domain.org",
            "user123@test-domain.com",
        ]
        for email in valid_emails:
            assert validate_email(email) is True

    def test_invalid_email(self):
        """Test invalid email addresses."""
        invalid_emails = [
            "invalid.email",
            "@example.com",
            "user@",
            "user @example.com",
            "",
            "a" * 250 + "@example.com",
        ]
        for email in invalid_emails:
            assert validate_email(email) is False

    def test_email_not_string(self):
        """Test non-string email."""
        assert validate_email(123) is False
        assert validate_email(None) is False


class TestPasswordValidator:
    """Tests for password strength validation."""

    def test_valid_password(self):
        """Test valid passwords."""
        valid_passwords = [
            "SecurePass123!",
            "MyPassword@2024",
            "Test$Pass123",
        ]
        for password in valid_passwords:
            is_valid, error = validate_password_strength(password)
            assert is_valid is True
            assert error is None

    def test_password_too_short(self):
        """Test password that's too short."""
        is_valid, error = validate_password_strength("Short1!")
        assert is_valid is False
        assert "at least 8 characters" in error

    def test_password_missing_uppercase(self):
        """Test password missing uppercase."""
        is_valid, error = validate_password_strength("lowercase123!")
        assert is_valid is False

    def test_password_missing_lowercase(self):
        """Test password missing lowercase."""
        is_valid, error = validate_password_strength("UPPERCASE123!")
        assert is_valid is False

    def test_password_missing_digit(self):
        """Test password missing digit."""
        is_valid, error = validate_password_strength("NoDigits@Here")
        assert is_valid is False

    def test_password_missing_special_char(self):
        """Test password missing special character."""
        is_valid, error = validate_password_strength("NoSpecial123")
        assert is_valid is False

    def test_password_not_string(self):
        """Test non-string password."""
        is_valid, error = validate_password_strength(123)
        assert is_valid is False


class TestFileFormatValidator:
    """Tests for file format validation."""

    def test_valid_resume_formats(self):
        """Test valid resume file formats."""
        valid_files = [
            "resume.pdf",
            "resume.docx",
            "resume.doc",
            "my_resume.PDF",
            "CV.DOCX",
        ]
        for filename in valid_files:
            assert validate_file_format(filename) is True

    def test_invalid_resume_formats(self):
        """Test invalid resume file formats."""
        invalid_files = [
            "resume.txt",
            "resume.doc.txt",
            "resume",
            "resume.xlsx",
            "resume.jpg",
        ]
        for filename in invalid_files:
            assert validate_file_format(filename) is False

    def test_file_format_not_string(self):
        """Test non-string filename."""
        assert validate_file_format(123) is False
        assert validate_file_format(None) is False

    def test_custom_allowed_formats(self):
        """Test with custom allowed formats."""
        assert validate_file_format("file.txt", allowed_formats=["txt"]) is True
        assert validate_file_format("file.pdf", allowed_formats=["txt"]) is False


class TestFileSizeValidator:
    """Tests for file size validation."""

    def test_valid_file_size(self):
        """Test valid file sizes."""
        valid_sizes = [
            0,
            1024,
            1024 * 1024,  # 1 MB
            5 * 1024 * 1024,  # 5 MB
            MAX_RESUME_SIZE_BYTES,  # 10 MB
        ]
        for size in valid_sizes:
            assert validate_file_size(size) is True

    def test_invalid_file_size(self):
        """Test invalid file sizes."""
        invalid_sizes = [
            -1,
            MAX_RESUME_SIZE_BYTES + 1,
            11 * 1024 * 1024,  # 11 MB
        ]
        for size in invalid_sizes:
            assert validate_file_size(size) is False

    def test_file_size_not_integer(self):
        """Test non-integer file size."""
        assert validate_file_size("1024") is False
        assert validate_file_size(None) is False


class TestJobTitleValidator:
    """Tests for job title validation."""

    def test_valid_job_title(self):
        """Test valid job titles."""
        valid_titles = [
            "Software Engineer",
            "Senior Data Scientist",
            "Product Manager - Remote",
            "Full Stack Developer (Python/React)",
        ]
        for title in valid_titles:
            is_valid, error = validate_job_title(title)
            assert is_valid is True
            assert error is None

    def test_job_title_too_short(self):
        """Test job title that's too short."""
        is_valid, error = validate_job_title("SE")
        assert is_valid is False
        assert "at least 3 characters" in error

    def test_job_title_too_long(self):
        """Test job title that's too long."""
        long_title = "A" * 256
        is_valid, error = validate_job_title(long_title)
        assert is_valid is False
        assert "must not exceed" in error

    def test_job_title_empty(self):
        """Test empty job title."""
        is_valid, error = validate_job_title("   ")
        assert is_valid is False

    def test_job_title_not_string(self):
        """Test non-string job title."""
        is_valid, error = validate_job_title(123)
        assert is_valid is False


class TestJobDescriptionValidator:
    """Tests for job description validation."""

    def test_valid_job_description(self):
        """Test valid job descriptions."""
        valid_descriptions = [
            "We are looking for a talented engineer to join our team.",
            "This is a great opportunity to work with cutting-edge technology and collaborate with experienced professionals.",
        ]
        for description in valid_descriptions:
            is_valid, error = validate_job_description(description)
            assert is_valid is True
            assert error is None

    def test_job_description_too_short(self):
        """Test job description that's too short."""
        is_valid, error = validate_job_description("Too short")
        assert is_valid is False
        assert "at least 10 characters" in error

    def test_job_description_too_long(self):
        """Test job description that's too long."""
        long_description = "A" * 10001
        is_valid, error = validate_job_description(long_description)
        assert is_valid is False
        assert "must not exceed" in error

    def test_job_description_empty(self):
        """Test empty job description."""
        is_valid, error = validate_job_description("   ")
        assert is_valid is False

    def test_job_description_not_string(self):
        """Test non-string job description."""
        is_valid, error = validate_job_description(123)
        assert is_valid is False


class TestJobFieldsValidator:
    """Tests for job fields validation."""

    def test_valid_job_fields(self):
        """Test valid job fields."""
        is_valid, error = validate_job_fields(
            title="Software Engineer",
            description="We are hiring a talented engineer.",
            location="San Francisco",
            salary_range="$100k-$150k",
        )
        assert is_valid is True
        assert error is None

    def test_invalid_title_in_fields(self):
        """Test invalid title in job fields."""
        is_valid, error = validate_job_fields(title="SE")
        assert is_valid is False

    def test_invalid_description_in_fields(self):
        """Test invalid description in job fields."""
        is_valid, error = validate_job_fields(description="Too short")
        assert is_valid is False

    def test_invalid_location_in_fields(self):
        """Test invalid location in job fields."""
        is_valid, error = validate_job_fields(location="A" * 256)
        assert is_valid is False

    def test_invalid_salary_range_in_fields(self):
        """Test invalid salary range in job fields."""
        is_valid, error = validate_job_fields(salary_range="A" * 101)
        assert is_valid is False


class TestUserIdValidator:
    """Tests for user ID validation."""

    def test_valid_user_id(self):
        """Test valid user IDs."""
        assert validate_user_id(1) is True
        assert validate_user_id(100) is True
        assert validate_user_id(999999) is True

    def test_invalid_user_id(self):
        """Test invalid user IDs."""
        assert validate_user_id(0) is False
        assert validate_user_id(-1) is False
        assert validate_user_id("1") is False
        assert validate_user_id(None) is False


class TestJobIdValidator:
    """Tests for job ID validation."""

    def test_valid_job_id(self):
        """Test valid job IDs."""
        assert validate_job_id(1) is True
        assert validate_job_id(100) is True
        assert validate_job_id(999999) is True

    def test_invalid_job_id(self):
        """Test invalid job IDs."""
        assert validate_job_id(0) is False
        assert validate_job_id(-1) is False
        assert validate_job_id("1") is False
        assert validate_job_id(None) is False
