"""
Job matching and recommendation service.

Handles semantic similarity search for job recommendations using ChromaDB,
filtering of already-applied jobs, and ranking of jobs by similarity score.
Provides a high-level interface for job matching operations with comprehensive
error handling and logging.
"""

import logging
from typing import List, Optional, Tuple, Dict, Any
from app.embeddings.chromadb_client import get_or_create_job_collection
from app.embeddings.resume_embeddings_service import get_resume_embeddings
from app.database import SessionLocal
from app.models import Job, Application
from app.utils.logger import get_logger

logger = get_logger(__name__)


def similarity_search(
    embeddings: List[float], limit: int = 10
) -> List[Dict[str, Any]]:
    """
    Perform semantic similarity search on job embeddings using ChromaDB.

    Queries the job_embeddings collection with the provided embeddings vector
    and returns the top matching jobs based on cosine similarity. Results include
    job IDs, similarity scores, and metadata.

    Args:
        embeddings: List of floats representing the query embedding vector
        limit: Maximum number of results to return (default: 10)

    Returns:
        List of dictionaries containing:
        - job_id: Unique identifier for the job
        - similarity_score: Cosine similarity score (0-1, higher is better)
        - metadata: Job metadata (title, location, recruiter_id, etc.)

    Raises:
        ValueError: If embeddings list is empty or invalid, or limit is invalid
        RuntimeError: If ChromaDB query operation fails
    """
    try:
        if not embeddings or not isinstance(embeddings, list):
            raise ValueError("Embeddings must be a non-empty list of floats.")

        if not all(isinstance(e, (int, float)) for e in embeddings):
            raise ValueError("All embedding values must be numeric.")

        if not isinstance(limit, int) or limit <= 0:
            raise ValueError(f"Limit must be a positive integer, got {limit}")

        logger.debug(
            f"Performing similarity search with embedding dimension {len(embeddings)}, "
            f"limit {limit}"
        )

        collection = get_or_create_job_collection()

        # Query ChromaDB for similar jobs
        # ChromaDB returns results sorted by distance (lower distance = higher similarity)
        results = collection.query(
            query_embeddings=[embeddings],
            n_results=limit,
        )

        if not results or not results.get("ids"):
            logger.debug("No similar jobs found in ChromaDB")
            return []

        # Process results and convert distances to similarity scores
        # ChromaDB uses cosine distance, so similarity = 1 - distance
        job_results = []
        job_ids = results["ids"][0]
        distances = results["distances"][0]
        metadatas = results["metadatas"][0]

        for job_id, distance, metadata in zip(job_ids, distances, metadatas):
            # Convert distance to similarity score (cosine similarity)
            # Distance ranges from 0 to 2 for cosine, similarity should be 0 to 1
            similarity_score = 1 - (distance / 2)
            similarity_score = max(0, min(1, similarity_score))  # Clamp to [0, 1]

            job_results.append(
                {
                    "job_id": int(job_id),
                    "similarity_score": similarity_score,
                    "metadata": metadata,
                }
            )

        logger.info(
            f"Similarity search completed. Found {len(job_results)} matching jobs"
        )

        return job_results

    except ValueError as e:
        logger.error(f"Validation error in similarity search: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to perform similarity search: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(f"Failed to perform similarity search: {str(e)}")


def filter_applied_jobs(user_id: int, jobs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Filter out jobs that a user has already applied to.

    Checks the applications table to determine which jobs the user has already
    applied for, and removes those jobs from the results list.

    Args:
        user_id: Unique identifier for the user
        jobs: List of job dictionaries from similarity search results

    Returns:
        Filtered list of jobs excluding already-applied jobs

    Raises:
        ValueError: If user_id is invalid or jobs list is invalid
        RuntimeError: If database query fails
    """
    try:
        if not isinstance(user_id, int) or user_id <= 0:
            raise ValueError(f"Invalid user_id: {user_id}. Must be a positive integer.")

        if not isinstance(jobs, list):
            raise ValueError("Jobs must be a list of dictionaries.")

        if not jobs:
            logger.debug(f"No jobs to filter for user {user_id}")
            return []

        logger.debug(
            f"Filtering applied jobs for user {user_id}. "
            f"Total jobs before filtering: {len(jobs)}"
        )

        db = SessionLocal()
        try:
            # Get all job IDs the user has already applied to
            applied_job_ids = db.query(Application.job_id).filter(
                Application.user_id == user_id
            ).all()

            applied_job_ids_set = {job_id[0] for job_id in applied_job_ids}

            logger.debug(
                f"User {user_id} has applied to {len(applied_job_ids_set)} jobs"
            )

            # Filter out applied jobs
            filtered_jobs = [
                job for job in jobs
                if job.get("job_id") not in applied_job_ids_set
            ]

            logger.info(
                f"Filtered jobs for user {user_id}. "
                f"Before: {len(jobs)}, After: {len(filtered_jobs)}"
            )

            return filtered_jobs

        finally:
            db.close()

    except ValueError as e:
        logger.error(f"Validation error filtering applied jobs: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to filter applied jobs for user {user_id}: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(
            f"Failed to filter applied jobs for user {user_id}: {str(e)}"
        )


def rank_by_similarity(
    jobs: List[Dict[str, Any]], scores: Optional[List[float]] = None
) -> List[Dict[str, Any]]:
    """
    Rank jobs by similarity score in descending order.

    Sorts the jobs list by similarity score (highest first). If scores are provided
    separately, they are used; otherwise, similarity scores are extracted from
    the job dictionaries.

    Args:
        jobs: List of job dictionaries containing similarity_score
        scores: Optional list of similarity scores (if not in job dictionaries)

    Returns:
        Sorted list of jobs ranked by similarity score (highest first)

    Raises:
        ValueError: If jobs list is invalid or scores don't match jobs count
        RuntimeError: If ranking operation fails
    """
    try:
        if not isinstance(jobs, list):
            raise ValueError("Jobs must be a list of dictionaries.")

        if not jobs:
            logger.debug("No jobs to rank")
            return []

        if scores is not None:
            if not isinstance(scores, list):
                raise ValueError("Scores must be a list of floats.")

            if len(scores) != len(jobs):
                raise ValueError(
                    f"Number of scores ({len(scores)}) must match number of jobs ({len(jobs)})"
                )

            if not all(isinstance(s, (int, float)) for s in scores):
                raise ValueError("All scores must be numeric.")

            logger.debug(
                f"Ranking {len(jobs)} jobs using provided scores"
            )

            # Create list of (job, score) tuples
            job_score_pairs = list(zip(jobs, scores))

            # Sort by score in descending order
            ranked_jobs = [
                job for job, _ in sorted(
                    job_score_pairs,
                    key=lambda x: x[1],
                    reverse=True
                )
            ]

        else:
            logger.debug(
                f"Ranking {len(jobs)} jobs using similarity_score from job dictionaries"
            )

            # Validate that all jobs have similarity_score
            for job in jobs:
                if "similarity_score" not in job:
                    raise ValueError(
                        f"Job {job.get('job_id')} missing 'similarity_score' field"
                    )

                if not isinstance(job["similarity_score"], (int, float)):
                    raise ValueError(
                        f"Job {job.get('job_id')} has invalid similarity_score type"
                    )

            # Sort by similarity_score in descending order
            ranked_jobs = sorted(
                jobs,
                key=lambda x: x["similarity_score"],
                reverse=True
            )

        logger.info(f"Ranked {len(ranked_jobs)} jobs by similarity score")

        return ranked_jobs

    except ValueError as e:
        logger.error(f"Validation error ranking jobs: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to rank jobs by similarity: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(f"Failed to rank jobs by similarity: {str(e)}")


def get_job_recommendations(user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Get personalized job recommendations for a user based on resume similarity.

    Retrieves the user's resume embeddings, performs a semantic similarity search
    against all job embeddings in ChromaDB, filters out already-applied jobs,
    and returns the top recommendations ranked by similarity score.

    The returned jobs include full details from the database (title, description,
    salary_range, location, etc.) along with the similarity score.

    Args:
        user_id: Unique identifier for the user
        limit: Maximum number of recommendations to return (default: 10)

    Returns:
        List of job recommendation dictionaries containing:
        - job_id: Unique identifier for the job
        - title: Job title
        - description: Job description
        - required_skills: Required skills for the job
        - experience_level: Required experience level
        - salary_range: Salary range for the job
        - location: Job location
        - job_type: Type of job (Full-time, Part-time, etc.)
        - recruiter_id: ID of the recruiter who posted the job
        - application_count: Number of applications received
        - similarity_score: Cosine similarity score (0-1)
        - created_at: Job creation timestamp

    Raises:
        ValueError: If user_id is invalid or limit is invalid
        RuntimeError: If any operation fails (embeddings retrieval, search, etc.)
    """
    try:
        if not isinstance(user_id, int) or user_id <= 0:
            raise ValueError(f"Invalid user_id: {user_id}. Must be a positive integer.")

        if not isinstance(limit, int) or limit <= 0:
            raise ValueError(f"Limit must be a positive integer, got {limit}")

        logger.info(
            f"Getting job recommendations for user {user_id} with limit {limit}"
        )

        # Step 1: Get user's resume embeddings
        logger.debug(f"Retrieving resume embeddings for user {user_id}")
        resume_embeddings = get_resume_embeddings(user_id)

        if resume_embeddings is None:
            logger.warning(
                f"No resume embeddings found for user {user_id}. "
                f"Cannot generate recommendations."
            )
            return []

        logger.debug(
            f"Resume embeddings retrieved for user {user_id}. "
            f"Dimension: {len(resume_embeddings)}"
        )

        # Step 2: Perform similarity search
        logger.debug(f"Performing similarity search for user {user_id}")
        similar_jobs = similarity_search(resume_embeddings, limit=limit * 2)

        if not similar_jobs:
            logger.info(f"No similar jobs found for user {user_id}")
            return []

        logger.debug(
            f"Found {len(similar_jobs)} similar jobs for user {user_id}"
        )

        # Step 3: Filter out already-applied jobs
        logger.debug(f"Filtering applied jobs for user {user_id}")
        filtered_jobs = filter_applied_jobs(user_id, similar_jobs)

        if not filtered_jobs:
            logger.info(
                f"All similar jobs have already been applied to by user {user_id}"
            )
            return []

        logger.debug(
            f"After filtering: {len(filtered_jobs)} jobs remain for user {user_id}"
        )

        # Step 4: Rank by similarity score
        logger.debug(f"Ranking jobs by similarity score for user {user_id}")
        ranked_jobs = rank_by_similarity(filtered_jobs)

        # Step 5: Limit to requested number and enrich with database details
        logger.debug(
            f"Enriching top {limit} jobs with database details for user {user_id}"
        )
        final_recommendations = ranked_jobs[:limit]

        db = SessionLocal()
        try:
            enriched_recommendations = []

            for job_info in final_recommendations:
                job_id = job_info["job_id"]
                similarity_score = job_info["similarity_score"]

                # Retrieve full job details from database
                job = db.query(Job).filter(Job.id == job_id).first()

                if job:
                    enriched_recommendations.append(
                        {
                            "job_id": job.id,
                            "title": job.title,
                            "description": job.description,
                            "required_skills": job.required_skills,
                            "experience_level": job.experience_level,
                            "salary_range": job.salary_range,
                            "location": job.location,
                            "job_type": job.job_type,
                            "recruiter_id": job.recruiter_id,
                            "application_count": job.application_count,
                            "similarity_score": similarity_score,
                            "created_at": job.created_at,
                        }
                    )
                else:
                    logger.warning(
                        f"Job {job_id} found in ChromaDB but not in database"
                    )

            logger.info(
                f"Generated {len(enriched_recommendations)} job recommendations "
                f"for user {user_id}"
            )

            return enriched_recommendations

        finally:
            db.close()

    except ValueError as e:
        logger.error(f"Validation error getting job recommendations: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to get job recommendations for user {user_id}: {str(e)}",
            exc_info=True,
        )
        raise RuntimeError(
            f"Failed to get job recommendations for user {user_id}: {str(e)}"
        )
