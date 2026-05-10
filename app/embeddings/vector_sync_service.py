"""
Vector sync service for managing job embeddings synchronization.

Handles queuing jobs for embedding synchronization and syncing pending jobs
to the vector database. Provides a high-level interface for vector database
synchronization operations with comprehensive error handling and logging.
"""

import logging
from typing import List, Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Job
from app.embeddings.job_embeddings_service import (
    generate_job_embeddings,
    store_job_embeddings,
    delete_job_embeddings,
)
from app.jobs.service import clear_reembedding_flag, get_jobs_pending_embedding
from app.utils.logger import get_logger

logger = get_logger(__name__)


class VectorSyncError(Exception):
    """Custom exception for vector sync errors."""
    pass


def queue_job_for_sync(job_id: int) -> bool:
    """
    Queue a job for vector database synchronization.

    Marks a job as pending re-embedding by setting the marked_for_reembedding flag.
    This function is typically called when a job is created or updated.

    Args:
        job_id: Unique identifier for the job to queue

    Returns:
        True if job was successfully queued for sync

    Raises:
        ValueError: If job_id is invalid
        RuntimeError: If database operation fails
    """
    try:
        if not isinstance(job_id, int) or job_id <= 0:
            raise ValueError(f"Invalid job_id: {job_id}. Must be a positive integer.")

        logger.debug(f"Queuing job {job_id} for vector sync")

        db = SessionLocal()
        try:
            job = db.query(Job).filter(Job.id == job_id).first()

            if not job:
                raise ValueError(f"Job with id {job_id} not found in database")

            # Mark job for re-embedding if not already marked
            if not job.marked_for_reembedding:
                job.marked_for_reembedding = True
                db.commit()
                logger.debug(f"Job {job_id} marked for re-embedding")
            else:
                logger.debug(f"Job {job_id} already marked for re-embedding")

            logger.info(f"Job {job_id} queued for vector sync successfully")
            return True

        finally:
            db.close()

    except ValueError as e:
        logger.error(f"Validation error queuing job for sync: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to queue job {job_id} for sync: {str(e)}", exc_info=True
        )
        raise RuntimeError(f"Failed to queue job {job_id} for sync: {str(e)}")


def sync_pending_jobs(recruiter_id: int) -> Dict[str, Any]:
    """
    Synchronize all pending jobs for a recruiter to the vector database.

    Retrieves all jobs marked for re-embedding for a specific recruiter,
    generates embeddings for each job, stores them in ChromaDB, and clears
    the re-embedding flag. Returns a summary of the sync operation.

    Args:
        recruiter_id: Unique identifier for the recruiter

    Returns:
        Dictionary containing:
        - status: "success", "partial", or "failed"
        - jobs_synced: Number of jobs successfully synced
        - errors: List of error messages encountered

    Raises:
        ValueError: If recruiter_id is invalid
        RuntimeError: If database operation fails
    """
    try:
        if not isinstance(recruiter_id, int) or recruiter_id <= 0:
            raise ValueError(
                f"Invalid recruiter_id: {recruiter_id}. Must be a positive integer."
            )

        logger.info(f"Starting vector sync for recruiter {recruiter_id}")

        db = SessionLocal()
        try:
            # Get all jobs marked for re-embedding for this recruiter
            pending_jobs = (
                db.query(Job)
                .filter(
                    Job.recruiter_id == recruiter_id,
                    Job.marked_for_reembedding == True,
                )
                .all()
            )

            if not pending_jobs:
                logger.info(f"No pending jobs to sync for recruiter {recruiter_id}")
                return {
                    "status": "success",
                    "jobs_synced": 0,
                    "errors": None,
                }

            logger.debug(
                f"Found {len(pending_jobs)} pending jobs for recruiter {recruiter_id}"
            )

            jobs_synced = 0
            errors: List[str] = []

            # Process each pending job
            for job in pending_jobs:
                try:
                    logger.debug(f"Syncing job {job.id} to vector database")

                    # Generate embeddings for the job
                    embeddings = generate_job_embeddings(job.id)

                    # Prepare metadata for ChromaDB
                    metadata = {
                        "job_id": job.id,
                        "recruiter_id": job.recruiter_id,
                        "title": job.title,
                        "location": job.location or "Not specified",
                        "created_at": job.created_at.isoformat(),
                    }

                    # Store embeddings in ChromaDB
                    store_job_embeddings(job.id, embeddings, metadata)

                    # Clear the re-embedding flag
                    clear_reembedding_flag(db, job.id)

                    jobs_synced += 1
                    logger.info(f"Job {job.id} synced successfully to vector database")

                except Exception as e:
                    error_msg = f"Failed to sync job {job.id}: {str(e)}"
                    logger.error(error_msg, exc_info=True)
                    errors.append(error_msg)

            # Determine overall status
            if jobs_synced == len(pending_jobs):
                status = "success"
            elif jobs_synced > 0:
                status = "partial"
            else:
                status = "failed"

            logger.info(
                f"Vector sync completed for recruiter {recruiter_id}. "
                f"Status: {status}, Jobs synced: {jobs_synced}/{len(pending_jobs)}"
            )

            return {
                "status": status,
                "jobs_synced": jobs_synced,
                "errors": errors if errors else None,
            }

        finally:
            db.close()

    except ValueError as e:
        logger.error(f"Validation error syncing pending jobs: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to sync pending jobs for recruiter {recruiter_id}: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(
            f"Failed to sync pending jobs for recruiter {recruiter_id}: {str(e)}"
        )


def get_pending_jobs_count(recruiter_id: int) -> int:
    """
    Get the count of pending jobs for a recruiter.

    Retrieves the number of jobs marked for re-embedding for a specific recruiter.

    Args:
        recruiter_id: Unique identifier for the recruiter

    Returns:
        Number of pending jobs

    Raises:
        ValueError: If recruiter_id is invalid
        RuntimeError: If database operation fails
    """
    try:
        if not isinstance(recruiter_id, int) or recruiter_id <= 0:
            raise ValueError(
                f"Invalid recruiter_id: {recruiter_id}. Must be a positive integer."
            )

        logger.debug(f"Getting pending jobs count for recruiter {recruiter_id}")

        db = SessionLocal()
        try:
            count = (
                db.query(Job)
                .filter(
                    Job.recruiter_id == recruiter_id,
                    Job.marked_for_reembedding == True,
                )
                .count()
            )

            logger.debug(
                f"Pending jobs count for recruiter {recruiter_id}: {count}"
            )
            return count

        finally:
            db.close()

    except ValueError as e:
        logger.error(f"Validation error getting pending jobs count: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to get pending jobs count for recruiter {recruiter_id}: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(
            f"Failed to get pending jobs count for recruiter {recruiter_id}: {str(e)}"
        )
