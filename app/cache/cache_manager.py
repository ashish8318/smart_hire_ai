"""
Cache manager service for storing and retrieving job recommendations.

Provides functionality for caching job recommendations with timestamp tracking
and stale cache detection (older than 7 days).
"""

import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from pathlib import Path
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Cache directory for storing cached jobs
CACHE_DIR = Path("./cache")
CACHE_DIR.mkdir(exist_ok=True)

# Cache expiration time in days
CACHE_EXPIRATION_DAYS = 7


def _get_cache_file_path(user_id: int) -> Path:
    """
    Get the cache file path for a user.

    Args:
        user_id: User ID

    Returns:
        Path to the cache file
    """
    return CACHE_DIR / f"user_{user_id}_jobs.json"


def store_cached_jobs(
    user_id: int,
    jobs: List[Dict[str, Any]],
    timestamp: Optional[datetime] = None
) -> bool:
    """
    Store cached job recommendations for a user.

    Saves job recommendations to a JSON file with a timestamp. The cache
    includes all job information and metadata needed for display.

    Args:
        user_id: User ID
        jobs: List of job dictionaries to cache
        timestamp: Timestamp of when jobs were cached (default: current time)

    Returns:
        True if caching was successful, False otherwise

    Raises:
        ValueError: If user_id is invalid or jobs list is invalid
    """
    try:
        if not isinstance(user_id, int) or user_id <= 0:
            raise ValueError(f"Invalid user_id: {user_id}. Must be a positive integer.")

        if not isinstance(jobs, list):
            raise ValueError("Jobs must be a list of dictionaries.")

        if timestamp is None:
            timestamp = datetime.utcnow()

        if not isinstance(timestamp, datetime):
            raise ValueError("Timestamp must be a datetime object.")

        logger.debug(f"Storing {len(jobs)} cached jobs for user {user_id}")

        cache_file = _get_cache_file_path(user_id)

        # Prepare cache data
        cache_data = {
            "user_id": user_id,
            "cached_at": timestamp.isoformat(),
            "jobs": jobs,
            "count": len(jobs),
        }

        # Write to file
        with open(cache_file, "w") as f:
            json.dump(cache_data, f, indent=2, default=str)

        logger.info(
            f"Successfully cached {len(jobs)} jobs for user {user_id} at {timestamp}"
        )

        return True

    except ValueError as e:
        logger.error(f"Validation error storing cached jobs: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to store cached jobs for user {user_id}: {str(e)}",
            exc_info=True
        )
        return False


def get_cached_jobs(user_id: int) -> Optional[Dict[str, Any]]:
    """
    Retrieve cached job recommendations for a user.

    Loads job recommendations from the cache file if it exists and is not stale.
    Returns None if cache doesn't exist or is stale.

    Args:
        user_id: User ID

    Returns:
        Dictionary containing:
        - jobs: List of cached job dictionaries
        - cached_at: Timestamp when jobs were cached
        - is_stale: Boolean indicating if cache is older than 7 days
        Or None if cache doesn't exist or is stale

    Raises:
        ValueError: If user_id is invalid
    """
    try:
        if not isinstance(user_id, int) or user_id <= 0:
            raise ValueError(f"Invalid user_id: {user_id}. Must be a positive integer.")

        logger.debug(f"Retrieving cached jobs for user {user_id}")

        cache_file = _get_cache_file_path(user_id)

        # Check if cache file exists
        if not cache_file.exists():
            logger.debug(f"No cache file found for user {user_id}")
            return None

        # Read cache file
        with open(cache_file, "r") as f:
            cache_data = json.load(f)

        # Parse cached_at timestamp
        cached_at = datetime.fromisoformat(cache_data["cached_at"])

        # Check if cache is stale
        now = datetime.utcnow()
        cache_age = now - cached_at
        is_stale = cache_age > timedelta(days=CACHE_EXPIRATION_DAYS)

        if is_stale:
            logger.info(
                f"Cache for user {user_id} is stale (age: {cache_age.days} days)"
            )
            return None

        logger.info(
            f"Retrieved {len(cache_data['jobs'])} cached jobs for user {user_id}"
        )

        return {
            "jobs": cache_data["jobs"],
            "cached_at": cached_at,
            "is_stale": False,
        }

    except ValueError as e:
        logger.error(f"Validation error retrieving cached jobs: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to retrieve cached jobs for user {user_id}: {str(e)}",
            exc_info=True
        )
        return None


def mark_cache_stale(user_id: int) -> bool:
    """
    Mark the cache for a user as stale by deleting the cache file.

    This function removes the cache file for a user, forcing a fresh
    recommendation retrieval on the next request.

    Args:
        user_id: User ID

    Returns:
        True if cache was marked stale (file deleted), False if no cache existed

    Raises:
        ValueError: If user_id is invalid
    """
    try:
        if not isinstance(user_id, int) or user_id <= 0:
            raise ValueError(f"Invalid user_id: {user_id}. Must be a positive integer.")

        logger.debug(f"Marking cache as stale for user {user_id}")

        cache_file = _get_cache_file_path(user_id)

        # Check if cache file exists
        if not cache_file.exists():
            logger.debug(f"No cache file found for user {user_id}")
            return False

        # Delete cache file
        cache_file.unlink()

        logger.info(f"Cache marked as stale for user {user_id}")

        return True

    except ValueError as e:
        logger.error(f"Validation error marking cache stale: {str(e)}")
        raise

    except Exception as e:
        logger.error(
            f"Failed to mark cache stale for user {user_id}: {str(e)}",
            exc_info=True
        )
        return False


def clear_all_caches() -> int:
    """
    Clear all cached job recommendations.

    Deletes all cache files in the cache directory.

    Returns:
        Number of cache files deleted
    """
    try:
        logger.debug("Clearing all cached jobs")

        count = 0
        for cache_file in CACHE_DIR.glob("user_*_jobs.json"):
            try:
                cache_file.unlink()
                count += 1
            except Exception as e:
                logger.warning(f"Failed to delete cache file {cache_file}: {str(e)}")

        logger.info(f"Cleared {count} cache files")

        return count

    except Exception as e:
        logger.error(f"Failed to clear all caches: {str(e)}", exc_info=True)
        return 0
