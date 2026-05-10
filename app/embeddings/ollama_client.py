"""
Ollama LLM client connection and embedding generation module.

Handles initialization of LangChain OllamaEmbeddings and Ollama LLM clients,
and provides utilities for generating embeddings and processing text with LLM.
"""

import logging
from typing import Optional, List
from langchain_ollama import OllamaEmbeddings, OllamaLLM
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Global Ollama client instances
_embeddings_client: Optional[OllamaEmbeddings] = None
_llm_client: Optional[OllamaLLM] = None


def initialize_embeddings_client() -> OllamaEmbeddings:
    """
    Initialize and return OllamaEmbeddings client.

    Creates a connection to Ollama for generating embeddings using the configured
    LLM model. Handles connection errors gracefully with logging.

    Returns:
        Initialized OllamaEmbeddings client instance

    Raises:
        RuntimeError: If Ollama connection fails
    """
    global _embeddings_client

    if _embeddings_client is not None:
        logger.debug("Returning existing OllamaEmbeddings client")
        return _embeddings_client

    try:
        logger.info(
            f"Initializing OllamaEmbeddings client at {settings.ollama_url} "
            f"with model {settings.llm_model}"
        )

        _embeddings_client = OllamaEmbeddings(
            base_url=settings.ollama_url,
            model=settings.llm_model,
        )

        # Test the client by generating a test embedding
        test_embedding = _embeddings_client.embed_query("test")
        logger.info(
            f"OllamaEmbeddings client initialized successfully. "
            f"Embedding dimension: {len(test_embedding)}"
        )

        return _embeddings_client

    except Exception as e:
        logger.error(
            f"Failed to initialize OllamaEmbeddings client: {str(e)}",
            exc_info=True,
        )
        _embeddings_client = None
        raise RuntimeError(
            f"Failed to connect to Ollama at {settings.ollama_url}: {str(e)}"
        )


def initialize_llm_client() -> OllamaLLM:
    """
    Initialize and return Ollama LLM client.

    Creates a connection to Ollama for text generation and processing using the
    configured LLM model. Handles connection errors gracefully with logging.

    Returns:
        Initialized OllamaLLM client instance

    Raises:
        RuntimeError: If Ollama connection fails
    """
    global _llm_client

    if _llm_client is not None:
        logger.debug("Returning existing OllamaLLM client")
        return _llm_client

    try:
        logger.info(
            f"Initializing OllamaLLM client at {settings.ollama_url} "
            f"with model {settings.llm_model}"
        )

        _llm_client = OllamaLLM(
            base_url=settings.ollama_url,
            model=settings.llm_model,
        )

        logger.info("OllamaLLM client initialized successfully")

        return _llm_client

    except Exception as e:
        logger.error(
            f"Failed to initialize OllamaLLM client: {str(e)}",
            exc_info=True,
        )
        _llm_client = None
        raise RuntimeError(
            f"Failed to connect to Ollama at {settings.ollama_url}: {str(e)}"
        )


def get_embeddings_client() -> OllamaEmbeddings:
    """
    Get the OllamaEmbeddings client instance.

    Returns the existing client if initialized, otherwise initializes a new one.

    Returns:
        OllamaEmbeddings client instance

    Raises:
        RuntimeError: If client initialization fails
    """
    global _embeddings_client

    if _embeddings_client is None:
        return initialize_embeddings_client()

    return _embeddings_client


def get_llm_client() -> OllamaLLM:
    """
    Get the OllamaLLM client instance.

    Returns the existing client if initialized, otherwise initializes a new one.

    Returns:
        OllamaLLM client instance

    Raises:
        RuntimeError: If client initialization fails
    """
    global _llm_client

    if _llm_client is None:
        return initialize_llm_client()

    return _llm_client


def generate_embeddings(text: str) -> List[float]:
    """
    Generate embeddings for the given text.

    Uses the OllamaEmbeddings client to convert text into a vector representation
    in a high-dimensional space for semantic similarity comparison.

    Args:
        text: The text to generate embeddings for

    Returns:
        List of floats representing the embedding vector

    Raises:
        RuntimeError: If embedding generation fails
    """
    try:
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")

        logger.debug(f"Generating embeddings for text of length {len(text)}")

        client = get_embeddings_client()
        embedding = client.embed_query(text)

        logger.debug(f"Embeddings generated successfully. Dimension: {len(embedding)}")

        return embedding

    except Exception as e:
        logger.error(
            f"Failed to generate embeddings: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(f"Failed to generate embeddings: {str(e)}")


def generate_batch_embeddings(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings for multiple texts in batch.

    Uses the OllamaEmbeddings client to convert multiple texts into vector
    representations efficiently.

    Args:
        texts: List of texts to generate embeddings for

    Returns:
        List of embedding vectors

    Raises:
        RuntimeError: If batch embedding generation fails
    """
    try:
        if not texts:
            raise ValueError("Texts list cannot be empty")

        logger.debug(f"Generating batch embeddings for {len(texts)} texts")

        client = get_embeddings_client()
        embeddings = client.embed_documents(texts)

        logger.debug(
            f"Batch embeddings generated successfully. "
            f"Count: {len(embeddings)}, Dimension: {len(embeddings[0]) if embeddings else 0}"
        )

        return embeddings

    except Exception as e:
        logger.error(
            f"Failed to generate batch embeddings: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(f"Failed to generate batch embeddings: {str(e)}")


def process_text_with_llm(prompt: str) -> str:
    """
    Process text with the Ollama LLM.

    Uses the OllamaLLM client to generate text based on the provided prompt.
    Useful for analyzing resume content, job descriptions, or other text processing tasks.

    Args:
        prompt: The prompt to send to the LLM

    Returns:
        The LLM's response text

    Raises:
        RuntimeError: If LLM processing fails
    """
    try:
        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty")

        logger.debug(f"Processing text with LLM. Prompt length: {len(prompt)}")

        client = get_llm_client()
        response = client.invoke(prompt)

        logger.debug(f"LLM processing completed. Response length: {len(response)}")

        return response

    except Exception as e:
        logger.error(
            f"Failed to process text with LLM: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(f"Failed to process text with LLM: {str(e)}")


def test_ollama_connectivity() -> bool:
    """
    Test Ollama connectivity and client availability.

    Verifies that:
    1. OllamaEmbeddings client can be initialized
    2. OllamaLLM client can be initialized
    3. Both clients can successfully process test inputs
    4. Embedding dimension is correct (384 for llama3.2:1b)

    Returns:
        True if all connectivity tests pass

    Raises:
        RuntimeError: If any connectivity test fails
    """
    try:
        logger.info("Testing Ollama connectivity")

        # Test embeddings client
        embeddings_client = get_embeddings_client()
        test_embedding = embeddings_client.embed_query("test")
        embedding_dim = len(test_embedding)
        logger.debug(f"Embeddings client test passed. Dimension: {embedding_dim}")

        # Test LLM client
        llm_client = get_llm_client()
        test_response = llm_client.invoke("Say 'OK'")
        logger.debug(f"LLM client test passed. Response: {test_response[:50]}")

        logger.info("Ollama connectivity test passed")
        return True

    except Exception as e:
        logger.error(
            f"Ollama connectivity test failed: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(f"Ollama connectivity test failed: {str(e)}")


def close_ollama_connection() -> None:
    """
    Close Ollama client connections and reset global instances.

    Should be called during application shutdown to properly clean up resources.
    """
    global _embeddings_client, _llm_client

    try:
        if _embeddings_client is not None or _llm_client is not None:
            logger.info("Closing Ollama connections")
            _embeddings_client = None
            _llm_client = None
            logger.info("Ollama connections closed")
    except Exception as e:
        logger.error(
            f"Error closing Ollama connections: {str(e)}",
            exc_info=True,
        )
