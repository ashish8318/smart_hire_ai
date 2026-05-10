"""
Tests for cache manager service.

Tests caching functionality for job recommendations.
"""

import pytest
import json
from datetime import datetime, timedelta
from pathlib import Path
from app.cache.cache_manager import (
    store_cached_jobs,
    get_cached_jobs,
    mark_cache_stale,
    clear_all_caches,
    _get_cache_file_path,
    CACHE_DIR,
)


@pytest.fixture
def sample_jobs():
    """Sample job data for testing."""
    return [
        {
            "job_id": 1,
            "title": "Software Engineer",
            "company_name": "Tech Corp",
            "location": "San Francisco",
            "salary_range": "$100k-$150k",
            "description": "Build amazing software",
            "similarity_score": 0.95,
        },
        {
            "job_id": 2,
            "title": "Data Scientist",
            "company_name": "Data Inc",
            "location": "New York",
            "salary_range": "$120k-$160k",
            "description": "Analyze big data",
            "similarity_score": 0.87,
        },
    ]


@pytest.fixture(autouse=True)
def cleanup_cache():
    """Clean up cache files after each test."""
    yield
    clear_all_caches()


class TestStoreCachedJobs:
    """Tests for store_cached_jobs function."""

    def test_store_cached_jobs_success(self, sample_jobs):
        """Test successful caching of jobs."""
        user_id = 1
        result = store_cached_jobs(user_id, sample_jobs)

        assert result is True
        assert _get_cache_file_path(user_id).exists()

    def test_store_cached_jobs_with_timestamp(self, sample_jobs):
        """Test caching with custom timestamp."""
        user_id = 1
        timestamp = datetime.utcnow() - timedelta(days=1)
        result = store_cached_jobs(user_id, sample_jobs, timestamp)

        assert result is True
        cache_file = _get_cache_file_path(user_id)
        with open(cache_file, "r") as f:
            data = json.load(f)
        assert data["cached_at"] == timestamp.isoformat()

    def test_store_cached_jobs_invalid_user_id(self, sample_jobs):
        """Test with invalid user ID."""
        with pytest.raises(ValueError):
            store_cached_jobs(-1, sample_jobs)

    def test_store_cached_jobs_invalid_jobs_list(self):
        """Test with invalid jobs list."""
        with pytest.raises(ValueError):
            store_cached_jobs(1, "not a list")

    def test_store_cached_jobs_empty_list(self):
        """Test with empty jobs list."""
        user_id = 1
        result = store_cached_jobs(user_id, [])

        assert result is True
        cache_file = _get_cache_file_path(user_id)
        with open(cache_file, "r") as f:
            data = json.load(f)
        assert data["count"] == 0


class TestGetCachedJobs:
    """Tests for get_cached_jobs function."""

    def test_get_cached_jobs_success(self, sample_jobs):
        """Test successful retrieval of cached jobs."""
        user_id = 1
        store_cached_jobs(user_id, sample_jobs)

        result = get_cached_jobs(user_id)

        assert result is not None
        assert len(result["jobs"]) == 2
        assert result["is_stale"] is False

    def test_get_cached_jobs_not_found(self):
        """Test retrieval when cache doesn't exist."""
        result = get_cached_jobs(999)

        assert result is None

    def test_get_cached_jobs_stale(self, sample_jobs):
        """Test retrieval of stale cache."""
        user_id = 1
        # Store cache with old timestamp (8 days ago)
        old_timestamp = datetime.utcnow() - timedelta(days=8)
        store_cached_jobs(user_id, sample_jobs, old_timestamp)

        result = get_cached_jobs(user_id)

        assert result is None

    def test_get_cached_jobs_invalid_user_id(self):
        """Test with invalid user ID."""
        with pytest.raises(ValueError):
            get_cached_jobs(-1)

    def test_get_cached_jobs_fresh(self, sample_jobs):
        """Test retrieval of fresh cache."""
        user_id = 1
        # Store cache with recent timestamp (1 day ago)
        recent_timestamp = datetime.utcnow() - timedelta(days=1)
        store_cached_jobs(user_id, sample_jobs, recent_timestamp)

        result = get_cached_jobs(user_id)

        assert result is not None
        assert result["is_stale"] is False


class TestMarkCacheStale:
    """Tests for mark_cache_stale function."""

    def test_mark_cache_stale_success(self, sample_jobs):
        """Test successful marking of cache as stale."""
        user_id = 1
        store_cached_jobs(user_id, sample_jobs)

        result = mark_cache_stale(user_id)

        assert result is True
        assert not _get_cache_file_path(user_id).exists()

    def test_mark_cache_stale_not_found(self):
        """Test marking non-existent cache as stale."""
        result = mark_cache_stale(999)

        assert result is False

    def test_mark_cache_stale_invalid_user_id(self):
        """Test with invalid user ID."""
        with pytest.raises(ValueError):
            mark_cache_stale(-1)


class TestClearAllCaches:
    """Tests for clear_all_caches function."""

    def test_clear_all_caches(self, sample_jobs):
        """Test clearing all caches."""
        # Store multiple caches
        store_cached_jobs(1, sample_jobs)
        store_cached_jobs(2, sample_jobs)
        store_cached_jobs(3, sample_jobs)

        count = clear_all_caches()

        assert count == 3
        assert not _get_cache_file_path(1).exists()
        assert not _get_cache_file_path(2).exists()
        assert not _get_cache_file_path(3).exists()

    def test_clear_all_caches_empty(self):
        """Test clearing when no caches exist."""
        count = clear_all_caches()

        assert count == 0
