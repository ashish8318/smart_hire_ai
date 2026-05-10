"""
Authentication module for Smart Hire AI.

Provides user and recruiter authentication services and API routes.
"""

from app.auth.service import (
    signup_user,
    login_user,
    signup_recruiter,
    login_recruiter,
    AuthenticationError,
    DuplicateEmailError,
)

from app.auth.routes import router

__all__ = [
    "signup_user",
    "login_user",
    "signup_recruiter",
    "login_recruiter",
    "AuthenticationError",
    "DuplicateEmailError",
    "router",
]

