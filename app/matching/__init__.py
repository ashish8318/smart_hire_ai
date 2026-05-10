"""
Job matching and recommendation service module.

Provides semantic similarity search and job recommendation functionality
using ChromaDB vector database and resume embeddings.
"""

from app.matching.service import (
    get_job_recommendations,
    similarity_search,
    filter_applied_jobs,
    rank_by_similarity,
)

__all__ = [
    "get_job_recommendations",
    "similarity_search",
    "filter_applied_jobs",
    "rank_by_similarity",
]
