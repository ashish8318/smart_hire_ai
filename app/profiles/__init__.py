"""
Profile management module for Smart Hire AI.

Provides user and recruiter profile management services and API routes.
"""

from app.profiles.service import (
    create_user_profile,
    get_user_profile,
    update_user_profile,
    create_recruiter_profile,
    get_recruiter_profile,
    update_recruiter_profile,
    ProfileNotFoundError,
)

from app.profiles.routes import router

__all__ = [
    "create_user_profile",
    "get_user_profile",
    "update_user_profile",
    "create_recruiter_profile",
    "get_recruiter_profile",
    "update_recruiter_profile",
    "ProfileNotFoundError",
    "router",
]

