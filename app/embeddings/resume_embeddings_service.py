"""
Resume embedding generation and management service.

Handles generation, storage, retrieval, and replacement of resume embeddings
in ChromaDB. Provides a high-level interface for resume embedding operations
with comprehensive error handling and logging.
"""

import logging
from typing import List, Optional
from app.embeddings.ollama_client import generate_embeddings
from app.embeddings.chromadb_client import get_or_create_resume_collection
from app.utils.logger import get_logger

logger = get_logger(__name__)


def store_resume_embeddings(user_id: int, embeddings: List[float]) -> bool:
    """
    Store resume embeddings in ChromaDB for a user.

    Stores the embedding vector in the resume_embeddings collection with the user_id
    as the document ID. This allows for efficient retrieval and similarity search.

    Args:
        user_id: Unique identifier for the user
        embeddings: List of floats representing the embedding vector

    Returns:
        True if embeddings were stored successfully

    Raises:
        ValueError: If user_id is invalid or embeddings list is empty
        RuntimeError: If ChromaDB storage operation fails
    """
    try:
        if not isinstance(user_id, int) or user_id <= 0:
            raise ValueError(f"Invalid user_id: {user_id}. Must be a positive integer.")

        if not embeddings or not isinstance(embeddings, list):
            raise ValueError("Embeddings must be a non-empty list of floats.")

        if not all(isinstance(e, (int, float)) for e in embeddings):
            raise ValueError("All embedding values must be numeric.")

        logger.debug(
            f"Storing resume embeddings for user {user_id}. "
            f"Embedding dimension: {len(embeddings)}"
        )

        collection = get_or_create_resume_collection()

        # Store embeddings in ChromaDB with user_id as the document ID
        collection.add(
            ids=[str(user_id)],
            embeddings=[embeddings],
            metadatas=[{"user_id": user_id}],
        )

        logger.info(
            f"Resume embeddings stored successfully for user {user_id}. "
            f"Dimension: {len(embeddings)}"
        )

        return True

    except ValueError as e:
        logger.error(f"Validation error storing resume embeddings: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to store resume embeddings for user {user_id}: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(
            f"Failed to store resume embeddings for user {user_id}: {str(e)}"
        )


def get_resume_embeddings(user_id: int) -> Optional[List[float]]:
    """
    Retrieve resume embeddings from ChromaDB for a user.

    Retrieves the stored embedding vector for a user from the resume_embeddings
    collection. Returns None if no embeddings exist for the user.

    Args:
        user_id: Unique identifier for the user

    Returns:
        List of floats representing the embedding vector, or None if not found

    Raises:
        ValueError: If user_id is invalid
        RuntimeError: If ChromaDB retrieval operation fails
    """
    try:
        if not isinstance(user_id, int) or user_id <= 0:
            raise ValueError(f"Invalid user_id: {user_id}. Must be a positive integer.")

        logger.debug(f"Retrieving resume embeddings for user {user_id}")

        collection = get_or_create_resume_collection()

        # Retrieve embeddings from ChromaDB using user_id as the document ID
        result = collection.get(ids=[str(user_id)])

        if not result or not result.get("embeddings"):
            logger.debug(f"No resume embeddings found for user {user_id}")
            return None

        embeddings = result["embeddings"][0]

        logger.debug(
            f"Resume embeddings retrieved successfully for user {user_id}. "
            f"Dimension: {len(embeddings)}"
        )

        return embeddings

    except ValueError as e:
        logger.error(f"Validation error retrieving resume embeddings: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to retrieve resume embeddings for user {user_id}: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(
            f"Failed to retrieve resume embeddings for user {user_id}: {str(e)}"
        )


def replace_resume_embeddings(user_id: int, new_embeddings: List[float]) -> bool:
    """
    Replace existing resume embeddings with new ones in ChromaDB.

    Deletes the old embeddings for a user and stores the new embeddings.
    This is typically called when a user uploads a new resume.

    Args:
        user_id: Unique identifier for the user
        new_embeddings: List of floats representing the new embedding vector

    Returns:
        True if embeddings were replaced successfully

    Raises:
        ValueError: If user_id is invalid or new_embeddings list is empty
        RuntimeError: If ChromaDB operation fails
    """
    try:
        if not isinstance(user_id, int) or user_id <= 0:
            raise ValueError(f"Invalid user_id: {user_id}. Must be a positive integer.")

        if not new_embeddings or not isinstance(new_embeddings, list):
            raise ValueError("New embeddings must be a non-empty list of floats.")

        if not all(isinstance(e, (int, float)) for e in new_embeddings):
            raise ValueError("All embedding values must be numeric.")

        logger.debug(
            f"Replacing resume embeddings for user {user_id}. "
            f"New embedding dimension: {len(new_embeddings)}"
        )

        collection = get_or_create_resume_collection()

        # Delete old embeddings if they exist
        try:
            collection.delete(ids=[str(user_id)])
            logger.debug(f"Old resume embeddings deleted for user {user_id}")
        except Exception as e:
            logger.debug(
                f"No existing embeddings to delete for user {user_id}: {str(e)}"
            )

        # Store new embeddings
        collection.add(
            ids=[str(user_id)],
            embeddings=[new_embeddings],
            metadatas=[{"user_id": user_id}],
        )

        logger.info(
            f"Resume embeddings replaced successfully for user {user_id}. "
            f"New dimension: {len(new_embeddings)}"
        )

        return True

    except ValueError as e:
        logger.error(f"Validation error replacing resume embeddings: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to replace resume embeddings for user {user_id}: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(
            f"Failed to replace resume embeddings for user {user_id}: {str(e)}"
        )


def generate_and_store_resume_embeddings(user_id: int, resume_text: str) -> bool:
    """
    Generate embeddings from resume text and store them in ChromaDB.

    Combines text embedding generation with storage in a single operation.
    This is the primary function for processing a new resume.

    Args:
        user_id: Unique identifier for the user
        resume_text: The extracted text content from the resume

    Returns:
        True if embeddings were generated and stored successfully

    Raises:
        ValueError: If user_id is invalid or resume_text is empty
        RuntimeError: If embedding generation or storage fails
    """
    try:
        if not isinstance(user_id, int) or user_id <= 0:
            raise ValueError(f"Invalid user_id: {user_id}. Must be a positive integer.")

        if not resume_text or not isinstance(resume_text, str):
            raise ValueError("Resume text must be a non-empty string.")

        if not resume_text.strip():
            raise ValueError("Resume text cannot be empty or whitespace only.")

        logger.info(
            f"Generating and storing resume embeddings for user {user_id}. "
            f"Text length: {len(resume_text)}"
        )

        # Generate embeddings from resume text
        embeddings = generate_embeddings(resume_text)

        # Store embeddings in ChromaDB
        store_resume_embeddings(user_id, embeddings)

        logger.info(
            f"Resume embeddings generated and stored successfully for user {user_id}"
        )

        return True

    except ValueError as e:
        logger.error(f"Validation error generating resume embeddings: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to generate and store resume embeddings for user {user_id}: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(
            f"Failed to generate and store resume embeddings for user {user_id}: {str(e)}"
        )


def delete_resume_embeddings(user_id: int) -> bool:
    """
    Delete resume embeddings from ChromaDB for a user.

    Removes the embedding vector from the resume_embeddings collection.
    This is typically called when a user deletes their account or resume.

    Args:
        user_id: Unique identifier for the user

    Returns:
        True if embeddings were deleted successfully

    Raises:
        ValueError: If user_id is invalid
        RuntimeError: If ChromaDB deletion operation fails
    """
    try:
        if not isinstance(user_id, int) or user_id <= 0:
            raise ValueError(f"Invalid user_id: {user_id}. Must be a positive integer.")

        logger.debug(f"Deleting resume embeddings for user {user_id}")

        collection = get_or_create_resume_collection()

        # Delete embeddings from ChromaDB
        collection.delete(ids=[str(user_id)])

        logger.info(f"Resume embeddings deleted successfully for user {user_id}")

        return True

    except ValueError as e:
        logger.error(f"Validation error deleting resume embeddings: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to delete resume embeddings for user {user_id}: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(
            f"Failed to delete resume embeddings for user {user_id}: {str(e)}"
        )
