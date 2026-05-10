"""
Job management module for Smart Hire AI.

Provides job CRUD operations and application counter management services.
"""

from app.jobs.service import (
    create_job,
    get_job,
    get_recruiter_jobs,
    update_job,
    delete_job,
    increment_application_count,
    get_application_count,
    mark_for_reembedding,
    get_jobs_pending_embedding,
    clear_reembedding_flag,
    JobError,
    JobNotFoundError,
)

from app.jobs.routes import router

__all__ = [
    "create_job",
    "get_job",
    "get_recruiter_jobs",
    "update_job",
    "delete_job",
    "increment_application_count",
    "get_application_count",
    "mark_for_reembedding",
    "get_jobs_pending_embedding",
    "clear_reembedding_flag",
    "JobError",
    "JobNotFoundError",
    "router",
]

