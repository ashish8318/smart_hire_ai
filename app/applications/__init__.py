"""
Application management module for Smart Hire AI.

Provides job application submission and tracking services.
"""

from app.applications.service import (
    create_application,
    get_user_applications,
    get_job_applications,
    get_application,
    get_application_count,
    check_existing_application,
    ApplicationError,
    ApplicationNotFoundError,
    DuplicateApplicationError,
)

from app.applications.routes import router

__all__ = [
    "create_application",
    "get_user_applications",
    "get_job_applications",
    "get_application",
    "get_application_count",
    "check_existing_application",
    "ApplicationError",
    "ApplicationNotFoundError",
    "DuplicateApplicationError",
    "router",
]

