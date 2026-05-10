"""
Job embedding generation and management service.

Handles generation, storage, retrieval, updating, and deletion of job embeddings
in ChromaDB. Provides a high-level interface for job embedding operations
with comprehensive error handling and logging.
"""

import logging
from typing import List, Optional, Dict, Any
from app.embeddings.ollama_client import generate_embeddings
from app.embeddings.chromadb_client import get_or_create_job_collection
from app.utils.logger import get_logger

logger = get_logger(__name__)


def generate_job_embeddings(job_id: int) -> List[float]:
    """
    Generate embeddings for a job based on its description and required skills.

    Retrieves the job from the database, combines the job description and required
    skills into a single text, and generates embeddings using the LLM.

    Args:
        job_id: Unique identifier for the job

    Returns:
        List of floats representing the embedding vector

    Raises:
        ValueError: If job_id is invalid
        RuntimeError: If job retrieval or embedding generation fails
    """
    try:
        if not isinstance(job_id, int) or job_id <= 0:
            raise ValueError(f"Invalid job_id: {job_id}. Must be a positive integer.")

        logger.debug(f"Generating embeddings for job {job_id}")

        # Import here to avoid circular imports
        from app.database import SessionLocal
        from app.models import Job

        db = SessionLocal()
        try:
            job = db.query(Job).filter(Job.id == job_id).first()

            if not job:
                raise ValueError(f"Job with id {job_id} not found in database")

            # Combine job description and required skills for embedding
            job_text = f"{job.title} {job.description}"
            if job.required_skills:
                job_text += f" {job.required_skills}"

            if not job_text.strip():
                raise ValueError(f"Job {job_id} has no text content for embedding")

            logger.debug(
                f"Generating embeddings for job {job_id}. Text length: {len(job_text)}"
            )

            # Generate embeddings from job text
            embeddings = generate_embeddings(job_text)

            logger.info(
                f"Job embeddings generated successfully for job {job_id}. "
                f"Dimension: {len(embeddings)}"
            )

            return embeddings

        finally:
            db.close()

    except ValueError as e:
        logger.error(f"Validation error generating job embeddings: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to generate embeddings for job {job_id}: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(
            f"Failed to generate embeddings for job {job_id}: {str(e)}"
        )


def store_job_embeddings(
    job_id: int, embeddings: List[float], metadata: Dict[str, Any]
) -> bool:
    """
    Store job embeddings in ChromaDB for a job.

    Stores the embedding vector in the job_embeddings collection with the job_id
    as the document ID and associated metadata. This allows for efficient retrieval
    and similarity search.

    Args:
        job_id: Unique identifier for the job
        embeddings: List of floats representing the embedding vector
        metadata: Dictionary containing job metadata (job_id, recruiter_id, title, location, created_at)

    Returns:
        True if embeddings were stored successfully

    Raises:
        ValueError: If job_id is invalid, embeddings list is empty, or metadata is invalid
        RuntimeError: If ChromaDB storage operation fails
    """
    try:
        if not isinstance(job_id, int) or job_id <= 0:
            raise ValueError(f"Invalid job_id: {job_id}. Must be a positive integer.")

        if not embeddings or not isinstance(embeddings, list):
            raise ValueError("Embeddings must be a non-empty list of floats.")

        if not all(isinstance(e, (int, float)) for e in embeddings):
            raise ValueError("All embedding values must be numeric.")

        if not isinstance(metadata, dict):
            raise ValueError("Metadata must be a dictionary.")

        if "job_id" not in metadata:
            raise ValueError("Metadata must contain 'job_id' field.")

        logger.debug(
            f"Storing job embeddings for job {job_id}. "
            f"Embedding dimension: {len(embeddings)}"
        )

        collection = get_or_create_job_collection()

        # Store embeddings in ChromaDB with job_id as the document ID
        collection.add(
            ids=[str(job_id)],
            embeddings=[embeddings],
            metadatas=[metadata],
        )

        logger.info(
            f"Job embeddings stored successfully for job {job_id}. "
            f"Dimension: {len(embeddings)}"
        )

        return True

    except ValueError as e:
        logger.error(f"Validation error storing job embeddings: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to store job embeddings for job {job_id}: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(
            f"Failed to store job embeddings for job {job_id}: {str(e)}"
        )


def update_job_embeddings(job_id: int, embeddings: List[float]) -> bool:
    """
    Update existing job embeddings in ChromaDB with new embeddings.

    Replaces the old embeddings for a job with new embeddings. This is typically
    called when a job description or required skills are updated.

    Args:
        job_id: Unique identifier for the job
        embeddings: List of floats representing the new embedding vector

    Returns:
        True if embeddings were updated successfully

    Raises:
        ValueError: If job_id is invalid or embeddings list is empty
        RuntimeError: If ChromaDB update operation fails
    """
    try:
        if not isinstance(job_id, int) or job_id <= 0:
            raise ValueError(f"Invalid job_id: {job_id}. Must be a positive integer.")

        if not embeddings or not isinstance(embeddings, list):
            raise ValueError("Embeddings must be a non-empty list of floats.")

        if not all(isinstance(e, (int, float)) for e in embeddings):
            raise ValueError("All embedding values must be numeric.")

        logger.debug(
            f"Updating job embeddings for job {job_id}. "
            f"New embedding dimension: {len(embeddings)}"
        )

        collection = get_or_create_job_collection()

        # Retrieve existing metadata
        result = collection.get(ids=[str(job_id)])

        if not result or not result.get("metadatas"):
            logger.warning(
                f"No existing embeddings found for job {job_id}. "
                f"Cannot update without existing metadata."
            )
            raise ValueError(
                f"No existing embeddings found for job {job_id}. "
                f"Use store_job_embeddings instead."
            )

        existing_metadata = result["metadatas"][0]

        # Delete old embeddings
        collection.delete(ids=[str(job_id)])
        logger.debug(f"Old job embeddings deleted for job {job_id}")

        # Store new embeddings with existing metadata
        collection.add(
            ids=[str(job_id)],
            embeddings=[embeddings],
            metadatas=[existing_metadata],
        )

        logger.info(
            f"Job embeddings updated successfully for job {job_id}. "
            f"New dimension: {len(embeddings)}"
        )

        return True

    except ValueError as e:
        logger.error(f"Validation error updating job embeddings: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to update job embeddings for job {job_id}: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(
            f"Failed to update job embeddings for job {job_id}: {str(e)}"
        )


def delete_job_embeddings(job_id: int) -> bool:
    """
    Delete job embeddings from ChromaDB for a job.

    Removes the embedding vector from the job_embeddings collection.
    This is typically called when a job is deleted.

    Args:
        job_id: Unique identifier for the job

    Returns:
        True if embeddings were deleted successfully

    Raises:
        ValueError: If job_id is invalid
        RuntimeError: If ChromaDB deletion operation fails
    """
    try:
        if not isinstance(job_id, int) or job_id <= 0:
            raise ValueError(f"Invalid job_id: {job_id}. Must be a positive integer.")

        logger.debug(f"Deleting job embeddings for job {job_id}")

        collection = get_or_create_job_collection()

        # Delete embeddings from ChromaDB
        collection.delete(ids=[str(job_id)])

        logger.info(f"Job embeddings deleted successfully for job {job_id}")

        return True

    except ValueError as e:
        logger.error(f"Validation error deleting job embeddings: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to delete job embeddings for job {job_id}: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(
            f"Failed to delete job embeddings for job {job_id}: {str(e)}"
        )


def get_job_embeddings(job_id: int) -> Optional[List[float]]:
    """
    Retrieve job embeddings from ChromaDB for a job.

    Retrieves the stored embedding vector for a job from the job_embeddings
    collection. Returns None if no embeddings exist for the job.

    Args:
        job_id: Unique identifier for the job

    Returns:
        List of floats representing the embedding vector, or None if not found

    Raises:
        ValueError: If job_id is invalid
        RuntimeError: If ChromaDB retrieval operation fails
    """
    try:
        if not isinstance(job_id, int) or job_id <= 0:
            raise ValueError(f"Invalid job_id: {job_id}. Must be a positive integer.")

        logger.debug(f"Retrieving job embeddings for job {job_id}")

        collection = get_or_create_job_collection()

        # Retrieve embeddings from ChromaDB using job_id as the document ID
        result = collection.get(ids=[str(job_id)])

        if not result or not result.get("embeddings"):
            logger.debug(f"No job embeddings found for job {job_id}")
            return None

        embeddings = result["embeddings"][0]

        logger.debug(
            f"Job embeddings retrieved successfully for job {job_id}. "
            f"Dimension: {len(embeddings)}"
        )

        return embeddings

    except ValueError as e:
        logger.error(f"Validation error retrieving job embeddings: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to retrieve job embeddings for job {job_id}: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(
            f"Failed to retrieve job embeddings for job {job_id}: {str(e)}"
        )
