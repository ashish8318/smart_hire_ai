"""
Configuration management module for Smart Hire AI.

Loads and validates environment variables from .env file.
Provides centralized configuration access throughout the application.
"""

import os
from typing import Optional
from pydantic import BaseModel, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database Configuration (Async)
    db_user: str = "postgres"
    db_password: str = "1234"
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "smart_hire_ai"

    # LLM Configuration
    ollama_base_url: str = "http://localhost:11434"
    llm_model: str = "llama3.2:1b"

    # ChromaDB Configuration
    chromadb_host: str = "localhost"
    chromadb_port: int = 8001

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    secret_key: str = "your-secret-key-change-in-production-12345678901234567890"

    # JWT Configuration
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24

    # File Upload Configuration
    max_resume_size_mb: int = 10
    resume_upload_dir: str = "./resume"
    allowed_resume_formats: str = "pdf,docx,doc"

    # Logging Configuration
    log_level: str = "INFO"
    log_format: str = "json"

    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        case_sensitive = False

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate that log level is one of the standard Python logging levels."""
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if v.upper() not in valid_levels:
            raise ValueError(
                f"Invalid log level: {v}. Must be one of {valid_levels}"
            )
        return v.upper()

    @field_validator("jwt_algorithm")
    @classmethod
    def validate_jwt_algorithm(cls, v: str) -> str:
        """Validate that JWT algorithm is supported."""
        valid_algorithms = {"HS256", "HS384", "HS512", "RS256"}
        if v.upper() not in valid_algorithms:
            raise ValueError(
                f"Invalid JWT algorithm: {v}. Must be one of {valid_algorithms}"
            )
        return v.upper()

    @field_validator("max_resume_size_mb")
    @classmethod
    def validate_max_resume_size(cls, v: int) -> int:
        """Validate that max resume size is positive."""
        if v <= 0:
            raise ValueError("max_resume_size_mb must be greater than 0")
        return v

    @field_validator("jwt_expiration_hours")
    @classmethod
    def validate_jwt_expiration(cls, v: int) -> int:
        """Validate that JWT expiration is positive."""
        if v <= 0:
            raise ValueError("jwt_expiration_hours must be greater than 0")
        return v

    @field_validator("api_port", "db_port", "chromadb_port")
    @classmethod
    def validate_port(cls, v: int) -> int:
        """Validate that port numbers are in valid range."""
        if not (1 <= v <= 65535):
            raise ValueError(f"Port must be between 1 and 65535, got {v}")
        return v

    @property
    def allowed_resume_formats_list(self) -> list:
        """Return allowed resume formats as a list."""
        return [fmt.strip() for fmt in self.allowed_resume_formats.split(",")]

    @property
    def database_url(self) -> str:
        """Return async database connection URL."""
        return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    @property
    def ollama_url(self) -> str:
        """Return Ollama connection URL."""
        return self.ollama_base_url


# Load settings from environment
try:
    settings = Settings()
except Exception as e:
    raise RuntimeError(
        f"Failed to load configuration from environment variables: {str(e)}"
    )
