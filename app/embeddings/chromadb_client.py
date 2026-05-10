"""
ChromaDB client connection and collection management module.

Handles initialization of ChromaDB client with SQLite backend,
creation/retrieval of collections, and provides utilities for vector database operations.
"""

import logging
from typing import Optional
import chromadb
from pathlib import Path
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Global ChromaDB client instance
_chroma_client: Optional[chromadb.Client] = None
_resume_collection: Optional[chromadb.Collection] = None
_job_collection: Optional[chromadb.Collection] = None

# ChromaDB persistence directory
CHROMA_DB_PATH = Path("./chroma_db")
CHROMA_DB_PATH.mkdir(exist_ok=True)


def initialize_chromadb_client() -> chromadb.Client:
    """
    Initialize and return ChromaDB client connection with SQLite backend.

    Creates a persistent ChromaDB client using SQLite for local storage.
    This is a simple, self-contained setup without external dependencies.

    Returns:
        Initialized ChromaDB client instance

    Raises:
        RuntimeError: If ChromaDB initialization fails
    """
    global _chroma_client

    if _chroma_client is not None:
        logger.debug("Returning existing ChromaDB client")
        return _chroma_client

    try:
        logger.info(f"Initializing ChromaDB client with SQLite backend at {CHROMA_DB_PATH}")

        # Create ChromaDB client with persistent SQLite backend
        _chroma_client = chromadb.PersistentClient(path=str(CHROMA_DB_PATH))

        logger.info("✓ ChromaDB client initialized successfully with SQLite backend")
        return _chroma_client

    except Exception as e:
        logger.error(f"Failed to initialize ChromaDB client: {str(e)}", exc_info=True)
        _chroma_client = None
        raise RuntimeError(f"Failed to initialize ChromaDB: {str(e)}")


def get_chromadb_client() -> chromadb.Client:
    """
    Get the ChromaDB client instance.

    Returns the existing client if initialized, otherwise initializes a new one.

    Returns:
        ChromaDB client instance

    Raises:
        RuntimeError: If client initialization fails
    """
    global _chroma_client

    if _chroma_client is None:
        return initialize_chromadb_client()

    return _chroma_client


def get_or_create_resume_collection() -> chromadb.Collection:
    """
    Get or create the resume_embeddings collection.

    Creates a collection for storing resume embeddings with metadata fields:
    - user_id: Unique identifier for the user
    - uploaded_at: Timestamp when resume was uploaded

    Returns:
        ChromaDB collection for resume embeddings

    Raises:
        RuntimeError: If collection creation fails
    """
    global _resume_collection

    if _resume_collection is not None:
        logger.debug("Returning existing resume collection")
        return _resume_collection

    try:
        client = get_chromadb_client()
        _resume_collection = client.get_or_create_collection(
            name="resume_embeddings",
            metadata={"hnsw:space": "cosine"}
        )
        logger.info("✓ Resume embeddings collection ready")
        return _resume_collection

    except Exception as e:
        logger.error(f"Failed to get/create resume collection: {str(e)}", exc_info=True)
        raise RuntimeError(f"Failed to get/create resume collection: {str(e)}")


def get_or_create_job_collection() -> chromadb.Collection:
    """
    Get or create the job_embeddings collection.

    Creates a collection for storing job embeddings with metadata fields:
    - job_id: Unique identifier for the job
    - recruiter_id: ID of the recruiter who posted the job
    - created_at: Timestamp when job was created

    Returns:
        ChromaDB collection for job embeddings

    Raises:
        RuntimeError: If collection creation fails
    """
    global _job_collection

    if _job_collection is not None:
        logger.debug("Returning existing job collection")
        return _job_collection

    try:
        client = get_chromadb_client()
        _job_collection = client.get_or_create_collection(
            name="job_embeddings",
            metadata={"hnsw:space": "cosine"}
        )
        logger.info("✓ Job embeddings collection ready")
        return _job_collection

    except Exception as e:
        logger.error(f"Failed to get/create job collection: {str(e)}", exc_info=True)
        raise RuntimeError(f"Failed to get/create job collection: {str(e)}")


def test_chromadb_connectivity() -> bool:
    """
    Test ChromaDB connectivity and collections.

    Verifies that ChromaDB is accessible and collections can be created/accessed.

    Returns:
        True if connectivity test passes

    Raises:
        RuntimeError: If connectivity test fails
    """
    try:
        logger.info("Testing ChromaDB connectivity...")
        
        # Initialize client
        client = get_chromadb_client()
        
        # Test collections
        resume_col = get_or_create_resume_collection()
        job_col = get_or_create_job_collection()
        
        logger.info("✓ ChromaDB connectivity test passed")
        return True

    except Exception as e:
        logger.error(f"ChromaDB connectivity test failed: {str(e)}", exc_info=True)
        raise RuntimeError(f"ChromaDB connectivity test failed: {str(e)}")


def close_chromadb_connection():
    """
    Close ChromaDB connection and reset global instances.
    
    Called during application shutdown to clean up resources.
    """
    global _chroma_client, _resume_collection, _job_collection
    
    try:
        logger.info("Closing ChromaDB connection...")
        _chroma_client = None
        _resume_collection = None
        _job_collection = None
        logger.info("✓ ChromaDB connection closed")
    except Exception as e:
        logger.error(f"Error closing ChromaDB connection: {str(e)}", exc_info=True)
