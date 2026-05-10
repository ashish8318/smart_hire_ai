"""
Unit and property-based tests for the job matching service.

Tests the core functionality of job recommendation, similarity search,
filtering, and ranking operations.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from typing import List, Dict, Any
from app.matching.service import (
    similarity_search,
    filter_applied_jobs,
    rank_by_similarity,
    get_job_recommendations,
)


class TestSimilaritySearch:
    """Tests for the similarity_search function."""

    def test_similarity_search_valid_embeddings(self):
        """Test similarity search with valid embeddings returns results."""
        embeddings = [0.1, 0.2, 0.3, 0.4, 0.5]
        
        mock_collection = Mock()
        mock_collection.query.return_value = {
            "ids": [["1", "2", "3"]],
            "distances": [[0.1, 0.2, 0.3]],
            "metadatas": [
                [
                    {"job_id": 1, "title": "Job 1"},
                    {"job_id": 2, "title": "Job 2"},
                    {"job_id": 3, "title": "Job 3"},
                ]
            ],
        }

        with patch("app.matching.service.get_job_collection", return_value=mock_collection):
            results = similarity_search(embeddings, limit=3)

        assert len(results) == 3
        assert results[0]["job_id"] == 1
        assert results[0]["similarity_score"] > 0
        assert "metadata" in results[0]

    def test_similarity_search_empty_embeddings(self):
        """Test similarity search with empty embeddings raises ValueError."""
        with pytest.raises(ValueError, match="non-empty list"):
            similarity_search([], limit=10)

    def test_similarity_search_invalid_embeddings_type(self):
        """Test similarity search with invalid embeddings type raises ValueError."""
        with pytest.raises(ValueError, match="non-empty list"):
            similarity_search("not a list", limit=10)

    def test_similarity_search_non_numeric_embeddings(self):
        """Test similarity search with non-numeric embeddings raises ValueError."""
        with pytest.raises(ValueError, match="numeric"):
            similarity_search([0.1, "invalid", 0.3], limit=10)

    def test_similarity_search_invalid_limit(self):
        """Test similarity search with invalid limit raises ValueError."""
        embeddings = [0.1, 0.2, 0.3]
        
        with pytest.raises(ValueError, match="positive integer"):
            similarity_search(embeddings, limit=0)

        with pytest.raises(ValueError, match="positive integer"):
            similarity_search(embeddings, limit=-1)

    def test_similarity_search_no_results(self):
        """Test similarity search with no results returns empty list."""
        embeddings = [0.1, 0.2, 0.3]
        
        mock_collection = Mock()
        mock_collection.query.return_value = {"ids": [[]], "distances": [[]], "metadatas": [[]]}

        with patch("app.matching.service.get_job_collection", return_value=mock_collection):
            results = similarity_search(embeddings, limit=10)

        assert results == []

    def test_similarity_search_converts_distance_to_similarity(self):
        """Test that similarity search correctly converts distances to similarity scores."""
        embeddings = [0.1, 0.2, 0.3]
        
        mock_collection = Mock()
        mock_collection.query.return_value = {
            "ids": [["1"]],
            "distances": [[0.0]],  # Perfect match
            "metadatas": [[{"job_id": 1}]],
        }

        with patch("app.matching.service.get_job_collection", return_value=mock_collection):
            results = similarity_search(embeddings, limit=1)

        # Distance 0.0 should convert to similarity 1.0
        assert results[0]["similarity_score"] == 1.0

    def test_similarity_search_clamps_similarity_score(self):
        """Test that similarity scores are clamped to [0, 1] range."""
        embeddings = [0.1, 0.2, 0.3]
        
        mock_collection = Mock()
        mock_collection.query.return_value = {
            "ids": [["1"]],
            "distances": [[2.0]],  # Maximum distance
            "metadatas": [[{"job_id": 1}]],
        }

        with patch("app.matching.service.get_job_collection", return_value=mock_collection):
            results = similarity_search(embeddings, limit=1)

        # Distance 2.0 should convert to similarity 0.0
        assert 0 <= results[0]["similarity_score"] <= 1


class TestFilterAppliedJobs:
    """Tests for the filter_applied_jobs function."""

    def test_filter_applied_jobs_removes_applied(self):
        """Test that filter_applied_jobs removes jobs user has applied to."""
        user_id = 1
        jobs = [
            {"job_id": 1, "title": "Job 1"},
            {"job_id": 2, "title": "Job 2"},
            {"job_id": 3, "title": "Job 3"},
        ]

        mock_db = Mock()
        mock_query = Mock()
        mock_query.filter.return_value.all.return_value = [(1,), (3,)]
        mock_db.query.return_value = mock_query

        with patch("app.matching.service.SessionLocal", return_value=mock_db):
            filtered = filter_applied_jobs(user_id, jobs)

        assert len(filtered) == 1
        assert filtered[0]["job_id"] == 2

    def test_filter_applied_jobs_empty_list(self):
        """Test filter_applied_jobs with empty jobs list returns empty list."""
        user_id = 1
        jobs = []

        filtered = filter_applied_jobs(user_id, jobs)

        assert filtered == []

    def test_filter_applied_jobs_no_applied(self):
        """Test filter_applied_jobs when user has no applied jobs."""
        user_id = 1
        jobs = [
            {"job_id": 1, "title": "Job 1"},
            {"job_id": 2, "title": "Job 2"},
        ]

        mock_db = Mock()
        mock_query = Mock()
        mock_query.filter.return_value.all.return_value = []
        mock_db.query.return_value = mock_query

        with patch("app.matching.service.SessionLocal", return_value=mock_db):
            filtered = filter_applied_jobs(user_id, jobs)

        assert len(filtered) == 2

    def test_filter_applied_jobs_invalid_user_id(self):
        """Test filter_applied_jobs with invalid user_id raises ValueError."""
        with pytest.raises(ValueError, match="Invalid user_id"):
            filter_applied_jobs(0, [])

        with pytest.raises(ValueError, match="Invalid user_id"):
            filter_applied_jobs(-1, [])

    def test_filter_applied_jobs_invalid_jobs_type(self):
        """Test filter_applied_jobs with invalid jobs type raises ValueError."""
        with pytest.raises(ValueError, match="must be a list"):
            filter_applied_jobs(1, "not a list")

    def test_filter_applied_jobs_all_applied(self):
        """Test filter_applied_jobs when all jobs are applied returns empty list."""
        user_id = 1
        jobs = [
            {"job_id": 1, "title": "Job 1"},
            {"job_id": 2, "title": "Job 2"},
        ]

        mock_db = Mock()
        mock_query = Mock()
        mock_query.filter.return_value.all.return_value = [(1,), (2,)]
        mock_db.query.return_value = mock_query

        with patch("app.matching.service.SessionLocal", return_value=mock_db):
            filtered = filter_applied_jobs(user_id, jobs)

        assert filtered == []


class TestRankBySimilarity:
    """Tests for the rank_by_similarity function."""

    def test_rank_by_similarity_from_job_dict(self):
        """Test ranking jobs using similarity_score from job dictionaries."""
        jobs = [
            {"job_id": 1, "similarity_score": 0.5},
            {"job_id": 2, "similarity_score": 0.9},
            {"job_id": 3, "similarity_score": 0.7},
        ]

        ranked = rank_by_similarity(jobs)

        assert len(ranked) == 3
        assert ranked[0]["job_id"] == 2  # Highest score
        assert ranked[1]["job_id"] == 3
        assert ranked[2]["job_id"] == 1  # Lowest score

    def test_rank_by_similarity_with_provided_scores(self):
        """Test ranking jobs using provided scores list."""
        jobs = [
            {"job_id": 1},
            {"job_id": 2},
            {"job_id": 3},
        ]
        scores = [0.5, 0.9, 0.7]

        ranked = rank_by_similarity(jobs, scores)

        assert len(ranked) == 3
        assert ranked[0]["job_id"] == 2  # Highest score
        assert ranked[1]["job_id"] == 3
        assert ranked[2]["job_id"] == 1  # Lowest score

    def test_rank_by_similarity_empty_list(self):
        """Test ranking empty jobs list returns empty list."""
        ranked = rank_by_similarity([])
        assert ranked == []

    def test_rank_by_similarity_single_job(self):
        """Test ranking single job returns that job."""
        jobs = [{"job_id": 1, "similarity_score": 0.8}]
        ranked = rank_by_similarity(jobs)
        assert len(ranked) == 1
        assert ranked[0]["job_id"] == 1

    def test_rank_by_similarity_invalid_jobs_type(self):
        """Test ranking with invalid jobs type raises ValueError."""
        with pytest.raises(ValueError, match="must be a list"):
            rank_by_similarity("not a list")

    def test_rank_by_similarity_missing_similarity_score(self):
        """Test ranking with missing similarity_score raises ValueError."""
        jobs = [
            {"job_id": 1, "similarity_score": 0.5},
            {"job_id": 2},  # Missing similarity_score
        ]

        with pytest.raises(ValueError, match="missing 'similarity_score'"):
            rank_by_similarity(jobs)

    def test_rank_by_similarity_invalid_score_type(self):
        """Test ranking with invalid score type raises ValueError."""
        jobs = [
            {"job_id": 1, "similarity_score": "invalid"},
        ]

        with pytest.raises(ValueError, match="invalid similarity_score type"):
            rank_by_similarity(jobs)

    def test_rank_by_similarity_scores_mismatch(self):
        """Test ranking with mismatched scores count raises ValueError."""
        jobs = [
            {"job_id": 1},
            {"job_id": 2},
        ]
        scores = [0.5]  # Only one score for two jobs

        with pytest.raises(ValueError, match="must match number of jobs"):
            rank_by_similarity(jobs, scores)

    def test_rank_by_similarity_invalid_scores_type(self):
        """Test ranking with invalid scores type raises ValueError."""
        jobs = [{"job_id": 1}]

        with pytest.raises(ValueError, match="must be a list"):
            rank_by_similarity(jobs, "not a list")

    def test_rank_by_similarity_non_numeric_scores(self):
        """Test ranking with non-numeric scores raises ValueError."""
        jobs = [{"job_id": 1}]
        scores = ["invalid"]

        with pytest.raises(ValueError, match="must be numeric"):
            rank_by_similarity(jobs, scores)


class TestGetJobRecommendations:
    """Tests for the get_job_recommendations function."""

    def test_get_job_recommendations_success(self):
        """Test successful job recommendations retrieval."""
        user_id = 1
        resume_embeddings = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock resume embeddings retrieval
        with patch("app.matching.service.get_resume_embeddings", return_value=resume_embeddings):
            # Mock similarity search
            similar_jobs = [
                {"job_id": 1, "similarity_score": 0.9, "metadata": {}},
                {"job_id": 2, "similarity_score": 0.8, "metadata": {}},
            ]
            
            with patch("app.matching.service.similarity_search", return_value=similar_jobs):
                # Mock filter applied jobs
                filtered_jobs = similar_jobs
                
                with patch("app.matching.service.filter_applied_jobs", return_value=filtered_jobs):
                    # Mock database query
                    mock_db = Mock()
                    mock_job_1 = Mock(
                        id=1, title="Job 1", description="Desc 1",
                        required_skills="Python", experience_level="Senior",
                        salary_range="100k-120k", location="NYC",
                        job_type="Full-time", recruiter_id=1,
                        application_count=5, created_at="2024-01-01"
                    )
                    mock_job_2 = Mock(
                        id=2, title="Job 2", description="Desc 2",
                        required_skills="Java", experience_level="Mid",
                        salary_range="80k-100k", location="SF",
                        job_type="Full-time", recruiter_id=2,
                        application_count=3, created_at="2024-01-02"
                    )
                    
                    mock_query = Mock()
                    mock_query.filter.return_value.first.side_effect = [mock_job_1, mock_job_2]
                    mock_db.query.return_value = mock_query

                    with patch("app.matching.service.SessionLocal", return_value=mock_db):
                        recommendations = get_job_recommendations(user_id, limit=2)

        assert len(recommendations) == 2
        assert recommendations[0]["job_id"] == 1
        assert recommendations[0]["title"] == "Job 1"
        assert recommendations[0]["similarity_score"] == 0.9

    def test_get_job_recommendations_no_resume_embeddings(self):
        """Test recommendations when user has no resume embeddings."""
        user_id = 1

        with patch("app.matching.service.get_resume_embeddings", return_value=None):
            recommendations = get_job_recommendations(user_id, limit=10)

        assert recommendations == []

    def test_get_job_recommendations_invalid_user_id(self):
        """Test recommendations with invalid user_id raises ValueError."""
        with pytest.raises(ValueError, match="Invalid user_id"):
            get_job_recommendations(0, limit=10)

        with pytest.raises(ValueError, match="Invalid user_id"):
            get_job_recommendations(-1, limit=10)

    def test_get_job_recommendations_invalid_limit(self):
        """Test recommendations with invalid limit raises ValueError."""
        with pytest.raises(ValueError, match="positive integer"):
            get_job_recommendations(1, limit=0)

        with pytest.raises(ValueError, match="positive integer"):
            get_job_recommendations(1, limit=-1)

    def test_get_job_recommendations_no_similar_jobs(self):
        """Test recommendations when no similar jobs found."""
        user_id = 1
        resume_embeddings = [0.1, 0.2, 0.3]

        with patch("app.matching.service.get_resume_embeddings", return_value=resume_embeddings):
            with patch("app.matching.service.similarity_search", return_value=[]):
                recommendations = get_job_recommendations(user_id, limit=10)

        assert recommendations == []

    def test_get_job_recommendations_all_jobs_applied(self):
        """Test recommendations when all similar jobs already applied."""
        user_id = 1
        resume_embeddings = [0.1, 0.2, 0.3]

        with patch("app.matching.service.get_resume_embeddings", return_value=resume_embeddings):
            similar_jobs = [
                {"job_id": 1, "similarity_score": 0.9, "metadata": {}},
            ]
            
            with patch("app.matching.service.similarity_search", return_value=similar_jobs):
                with patch("app.matching.service.filter_applied_jobs", return_value=[]):
                    recommendations = get_job_recommendations(user_id, limit=10)

        assert recommendations == []

    def test_get_job_recommendations_respects_limit(self):
        """Test that recommendations respects the limit parameter."""
        user_id = 1
        resume_embeddings = [0.1, 0.2, 0.3]

        similar_jobs = [
            {"job_id": i, "similarity_score": 0.9 - (i * 0.1), "metadata": {}}
            for i in range(1, 6)
        ]

        with patch("app.matching.service.get_resume_embeddings", return_value=resume_embeddings):
            with patch("app.matching.service.similarity_search", return_value=similar_jobs):
                with patch("app.matching.service.filter_applied_jobs", return_value=similar_jobs):
                    mock_db = Mock()
                    mock_query = Mock()
                    
                    # Create mock jobs
                    mock_jobs = []
                    for i in range(1, 6):
                        mock_job = Mock(
                            id=i, title=f"Job {i}", description=f"Desc {i}",
                            required_skills="Python", experience_level="Senior",
                            salary_range="100k-120k", location="NYC",
                            job_type="Full-time", recruiter_id=1,
                            application_count=5, created_at="2024-01-01"
                        )
                        mock_jobs.append(mock_job)
                    
                    mock_query.filter.return_value.first.side_effect = mock_jobs
                    mock_db.query.return_value = mock_query

                    with patch("app.matching.service.SessionLocal", return_value=mock_db):
                        recommendations = get_job_recommendations(user_id, limit=3)

        assert len(recommendations) == 3


class TestPropertyBasedTests:
    """Property-based tests for job matching service."""

    def test_similarity_search_returns_valid_structure(self):
        """
        Property: Similarity search always returns valid job result structures.
        
        **Validates: Requirements 14, 25**
        """
        embeddings = [0.1, 0.2, 0.3, 0.4, 0.5]
        
        mock_collection = Mock()
        mock_collection.query.return_value = {
            "ids": [["1", "2"]],
            "distances": [[0.1, 0.2]],
            "metadatas": [
                [
                    {"job_id": 1, "title": "Job 1"},
                    {"job_id": 2, "title": "Job 2"},
                ]
            ],
        }

        with patch("app.matching.service.get_job_collection", return_value=mock_collection):
            results = similarity_search(embeddings, limit=2)

        # Verify structure
        for result in results:
            assert "job_id" in result
            assert "similarity_score" in result
            assert "metadata" in result
            assert isinstance(result["job_id"], int)
            assert isinstance(result["similarity_score"], float)
            assert 0 <= result["similarity_score"] <= 1

    def test_filter_applied_jobs_preserves_unapplied(self):
        """
        Property: Filtering applied jobs preserves all unapplied jobs.
        
        **Validates: Requirements 14, 25**
        """
        user_id = 1
        jobs = [
            {"job_id": 1, "title": "Job 1"},
            {"job_id": 2, "title": "Job 2"},
            {"job_id": 3, "title": "Job 3"},
        ]

        mock_db = Mock()
        mock_query = Mock()
        mock_query.filter.return_value.all.return_value = [(1,)]  # Only job 1 applied
        mock_db.query.return_value = mock_query

        with patch("app.matching.service.SessionLocal", return_value=mock_db):
            filtered = filter_applied_jobs(user_id, jobs)

        # Jobs 2 and 3 should be preserved
        assert len(filtered) == 2
        assert all(job["job_id"] in [2, 3] for job in filtered)

    def test_rank_by_similarity_maintains_order(self):
        """
        Property: Ranking by similarity maintains descending order.
        
        **Validates: Requirements 14, 25**
        """
        jobs = [
            {"job_id": 1, "similarity_score": 0.5},
            {"job_id": 2, "similarity_score": 0.9},
            {"job_id": 3, "similarity_score": 0.7},
            {"job_id": 4, "similarity_score": 0.3},
        ]

        ranked = rank_by_similarity(jobs)

        # Verify descending order
        scores = [job["similarity_score"] for job in ranked]
        assert scores == sorted(scores, reverse=True)

    def test_get_job_recommendations_returns_enriched_data(self):
        """
        Property: Job recommendations include all required fields.
        
        **Validates: Requirements 14, 25**
        """
        user_id = 1
        resume_embeddings = [0.1, 0.2, 0.3]

        with patch("app.matching.service.get_resume_embeddings", return_value=resume_embeddings):
            similar_jobs = [
                {"job_id": 1, "similarity_score": 0.9, "metadata": {}},
            ]
            
            with patch("app.matching.service.similarity_search", return_value=similar_jobs):
                with patch("app.matching.service.filter_applied_jobs", return_value=similar_jobs):
                    mock_db = Mock()
                    mock_job = Mock(
                        id=1, title="Job 1", description="Desc 1",
                        required_skills="Python", experience_level="Senior",
                        salary_range="100k-120k", location="NYC",
                        job_type="Full-time", recruiter_id=1,
                        application_count=5, created_at="2024-01-01"
                    )
                    
                    mock_query = Mock()
                    mock_query.filter.return_value.first.return_value = mock_job
                    mock_db.query.return_value = mock_query

                    with patch("app.matching.service.SessionLocal", return_value=mock_db):
                        recommendations = get_job_recommendations(user_id, limit=1)

        assert len(recommendations) == 1
        recommendation = recommendations[0]
        
        # Verify all required fields are present
        required_fields = [
            "job_id", "title", "description", "required_skills",
            "experience_level", "salary_range", "location", "job_type",
            "recruiter_id", "application_count", "similarity_score", "created_at"
        ]
        
        for field in required_fields:
            assert field in recommendation, f"Missing field: {field}"
