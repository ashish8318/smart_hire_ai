"""
Embeddings and vector database module.

Provides ChromaDB client initialization, collection management,
Ollama LLM integration, and vector database operations for resume and job embeddings.
"""

from app.embeddings.chromadb_client import (
    initialize_chromadb_client,
    get_chromadb_client,
    get_or_create_resume_collection,
    get_or_create_job_collection,
    test_chromadb_connectivity,
    close_chromadb_connection,
)

from app.embeddings.ollama_client import (
    initialize_embeddings_client,
    initialize_llm_client,
    get_embeddings_client,
    get_llm_client,
    generate_embeddings,
    generate_batch_embeddings,
    process_text_with_llm,
    test_ollama_connectivity,
    close_ollama_connection,
)

from app.embeddings.resume_embeddings_service import (
    store_resume_embeddings,
    get_resume_embeddings,
    replace_resume_embeddings,
    generate_and_store_resume_embeddings,
    delete_resume_embeddings,
)

__all__ = [
    # ChromaDB
    "initialize_chromadb_client",
    "get_chromadb_client",
    "get_or_create_resume_collection",
    "get_or_create_job_collection",
    "test_chromadb_connectivity",
    "close_chromadb_connection",
    # Ollama
    "initialize_embeddings_client",
    "initialize_llm_client",
    "get_embeddings_client",
    "get_llm_client",
    "generate_embeddings",
    "generate_batch_embeddings",
    "process_text_with_llm",
    "test_ollama_connectivity",
    "close_ollama_connection",
    # Resume Embeddings Service
    "store_resume_embeddings",
    "get_resume_embeddings",
    "replace_resume_embeddings",
    "generate_and_store_resume_embeddings",
    "delete_resume_embeddings",
]
