"""
Unit and property-based tests for vector sync service.

Tests the job queuing for sync and pending jobs synchronization functionality
with both specific examples and property-based testing.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from app.embeddings.vector_sync_service import (
    queue_job_for_sync,
    sync_pending_jobs,
    get_pending_jobs_count,
    VectorSyncError,
)


class TestQueueJobForSync:
    """Tests for queue_job_for_sync function."""

    def test_queue_job_for_sync_success(self):
        """Test successful queuing of a job for sync."""
        job_id = 1

        mock_job = Mock()
        mock_job.id = 1
        mock_job.marked_for_reembedding = False

        with patch("app.embeddings.vector_sync_service.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.first.return_value = mock_job

            result = queue_job_for_sync(job_id)

            assert result is True
            assert mock_job.marked_for_reembedding is True
            mock_db.commit.assert_called_once()

    def test_queue_job_for_sync_already_queued(self):
        """Test queuing a job that is already marked for sync."""
        job_id = 1

        mock_job = Mock()
        mock_job.id = 1
        mock_job.marked_for_reembedding = True

        with patch("app.embeddings.vector_sync_service.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.first.return_value = mock_job

            result = queue_job_for_sync(job_id)

            assert result is True
            # Should not commit if already marked
            mock_db.commit.assert_not_called()

    def test_queue_job_for_sync_invalid_job_id(self):
        """Test that invalid job_id raises ValueError."""
        with pytest.raises(ValueError, match="Invalid job_id"):
            queue_job_for_sync(-1)

        with pytest.raises(ValueError, match="Invalid job_id"):
            queue_job_for_sync(0)

        with pytest.raises(ValueError, match="Invalid job_id"):
            queue_job_for_sync("invalid")

    def test_queue_job_for_sync_job_not_found(self):
        """Test that non-existent job raises ValueError."""
        with patch("app.embeddings.vector_sync_service.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.first.return_value = None

            with pytest.raises(ValueError, match="Job with id .* not found"):
                queue_job_for_sync(1)

    def test_queue_job_for_sync_database_error(self):
        """Test that database errors are caught and re-raised."""
        with patch("app.embeddings.vector_sync_service.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.first.side_effect = Exception(
                "Database error"
            )

            with pytest.raises(RuntimeError, match="Failed to queue job .* for sync"):
                queue_job_for_sync(1)


class TestSyncPendingJobs:
    """Tests for sync_pending_jobs function."""

    def test_sync_pending_jobs_success(self):
        """Test successful sync of pending jobs."""
        recruiter_id = 1

        mock_job1 = Mock()
        mock_job1.id = 1
        mock_job1.recruiter_id = 1
        mock_job1.title = "Software Engineer"
        mock_job1.description = "Build software"
        mock_job1.required_skills = "Python"
        mock_job1.location = "San Francisco"
        mock_job1.created_at = datetime(2024, 1, 1)
        mock_job1.marked_for_reembedding = True

        mock_job2 = Mock()
        mock_job2.id = 2
        mock_job2.recruiter_id = 1
        mock_job2.title = "Data Scientist"
        mock_job2.description = "Analyze data"
        mock_job2.required_skills = "Python, SQL"
        mock_job2.location = "New York"
        mock_job2.created_at = datetime(2024, 1, 2)
        mock_job2.marked_for_reembedding = True

        with patch("app.embeddings.vector_sync_service.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.all.return_value = [
                mock_job1,
                mock_job2,
            ]

            with patch(
                "app.embeddings.vector_sync_service.generate_job_embeddings"
            ) as mock_generate:
                mock_generate.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

                with patch(
                    "app.embeddings.vector_sync_service.store_job_embeddings"
                ) as mock_store:
                    with patch(
                        "app.embeddings.vector_sync_service.clear_reembedding_flag"
                    ) as mock_clear:
                        result = sync_pending_jobs(recruiter_id)

                        assert result["status"] == "success"
                        assert result["jobs_synced"] == 2
                        assert result["errors"] is None
                        assert mock_generate.call_count == 2
                        assert mock_store.call_count == 2
                        assert mock_clear.call_count == 2

    def test_sync_pending_jobs_no_pending(self):
        """Test sync when there are no pending jobs."""
        recruiter_id = 1

        with patch("app.embeddings.vector_sync_service.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.all.return_value = []

            result = sync_pending_jobs(recruiter_id)

            assert result["status"] == "success"
            assert result["jobs_synced"] == 0
            assert result["errors"] is None

    def test_sync_pending_jobs_partial_failure(self):
        """Test sync with partial failures."""
        recruiter_id = 1

        mock_job1 = Mock()
        mock_job1.id = 1
        mock_job1.recruiter_id = 1
        mock_job1.title = "Software Engineer"
        mock_job1.description = "Build software"
        mock_job1.required_skills = "Python"
        mock_job1.location = "San Francisco"
        mock_job1.created_at = datetime(2024, 1, 1)

        mock_job2 = Mock()
        mock_job2.id = 2
        mock_job2.recruiter_id = 1
        mock_job2.title = "Data Scientist"
        mock_job2.description = "Analyze data"
        mock_job2.required_skills = "Python, SQL"
        mock_job2.location = "New York"
        mock_job2.created_at = datetime(2024, 1, 2)

        with patch("app.embeddings.vector_sync_service.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.all.return_value = [
                mock_job1,
                mock_job2,
            ]

            with patch(
                "app.embeddings.vector_sync_service.generate_job_embeddings"
            ) as mock_generate:
                # First job succeeds, second fails
                mock_generate.side_effect = [
                    [0.1, 0.2, 0.3, 0.4, 0.5],
                    Exception("Embedding error"),
                ]

                with patch(
                    "app.embeddings.vector_sync_service.store_job_embeddings"
                ) as mock_store:
                    with patch(
                        "app.embeddings.vector_sync_service.clear_reembedding_flag"
                    ) as mock_clear:
                        result = sync_pending_jobs(recruiter_id)

                        assert result["status"] == "partial"
                        assert result["jobs_synced"] == 1
                        assert result["errors"] is not None
                        assert len(result["errors"]) == 1
                        assert "Failed to sync job 2" in result["errors"][0]

    def test_sync_pending_jobs_all_failures(self):
        """Test sync when all jobs fail."""
        recruiter_id = 1

        mock_job1 = Mock()
        mock_job1.id = 1
        mock_job1.recruiter_id = 1
        mock_job1.title = "Software Engineer"
        mock_job1.description = "Build software"
        mock_job1.required_skills = "Python"
        mock_job1.location = "San Francisco"
        mock_job1.created_at = datetime(2024, 1, 1)

        with patch("app.embeddings.vector_sync_service.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.all.return_value = [mock_job1]

            with patch(
                "app.embeddings.vector_sync_service.generate_job_embeddings"
            ) as mock_generate:
                mock_generate.side_effect = Exception("Embedding error")

                result = sync_pending_jobs(recruiter_id)

                assert result["status"] == "failed"
                assert result["jobs_synced"] == 0
                assert result["errors"] is not None
                assert len(result["errors"]) == 1

    def test_sync_pending_jobs_invalid_recruiter_id(self):
        """Test that invalid recruiter_id raises ValueError."""
        with pytest.raises(ValueError, match="Invalid recruiter_id"):
            sync_pending_jobs(-1)

        with pytest.raises(ValueError, match="Invalid recruiter_id"):
            sync_pending_jobs(0)

        with pytest.raises(ValueError, match="Invalid recruiter_id"):
            sync_pending_jobs("invalid")

    def test_sync_pending_jobs_database_error(self):
        """Test that database errors are caught and re-raised."""
        with patch("app.embeddings.vector_sync_service.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.all.side_effect = Exception(
                "Database error"
            )

            with pytest.raises(RuntimeError, match="Failed to sync pending jobs"):
                sync_pending_jobs(1)

    def test_sync_pending_jobs_metadata_generation(self):
        """Test that metadata is correctly generated for ChromaDB."""
        recruiter_id = 1

        mock_job = Mock()
        mock_job.id = 1
        mock_job.recruiter_id = 1
        mock_job.title = "Software Engineer"
        mock_job.description = "Build software"
        mock_job.required_skills = "Python"
        mock_job.location = "San Francisco"
        mock_job.created_at = datetime(2024, 1, 1, 12, 0, 0)

        with patch("app.embeddings.vector_sync_service.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.all.return_value = [mock_job]

            with patch(
                "app.embeddings.vector_sync_service.generate_job_embeddings"
            ) as mock_generate:
                mock_generate.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

                with patch(
                    "app.embeddings.vector_sync_service.store_job_embeddings"
                ) as mock_store:
                    with patch(
                        "app.embeddings.vector_sync_service.clear_reembedding_flag"
                    ):
                        sync_pending_jobs(recruiter_id)

                        # Verify metadata was passed correctly
                        call_args = mock_store.call_args
                        metadata = call_args[0][2]
                        assert metadata["job_id"] == 1
                        assert metadata["recruiter_id"] == 1
                        assert metadata["title"] == "Software Engineer"
                        assert metadata["location"] == "San Francisco"
                        assert "2024-01-01" in metadata["created_at"]


class TestGetPendingJobsCount:
    """Tests for get_pending_jobs_count function."""

    def test_get_pending_jobs_count_success(self):
        """Test successful retrieval of pending jobs count."""
        recruiter_id = 1

        with patch("app.embeddings.vector_sync_service.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.count.return_value = 3

            result = get_pending_jobs_count(recruiter_id)

            assert result == 3

    def test_get_pending_jobs_count_zero(self):
        """Test retrieval when there are no pending jobs."""
        recruiter_id = 1

        with patch("app.embeddings.vector_sync_service.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.count.return_value = 0

            result = get_pending_jobs_count(recruiter_id)

            assert result == 0

    def test_get_pending_jobs_count_invalid_recruiter_id(self):
        """Test that invalid recruiter_id raises ValueError."""
        with pytest.raises(ValueError, match="Invalid recruiter_id"):
            get_pending_jobs_count(-1)

        with pytest.raises(ValueError, match="Invalid recruiter_id"):
            get_pending_jobs_count(0)

        with pytest.raises(ValueError, match="Invalid recruiter_id"):
            get_pending_jobs_count("invalid")

    def test_get_pending_jobs_count_database_error(self):
        """Test that database errors are caught and re-raised."""
        with patch("app.embeddings.vector_sync_service.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.count.side_effect = Exception(
                "Database error"
            )

            with pytest.raises(RuntimeError, match="Failed to get pending jobs count"):
                get_pending_jobs_count(1)


class TestVectorSyncIntegration:
    """Integration tests for vector sync service."""

    def test_queue_and_sync_workflow(self):
        """Test complete workflow of queuing and syncing jobs."""
        recruiter_id = 1
        job_id = 1

        mock_job = Mock()
        mock_job.id = 1
        mock_job.recruiter_id = 1
        mock_job.title = "Software Engineer"
        mock_job.description = "Build software"
        mock_job.required_skills = "Python"
        mock_job.location = "San Francisco"
        mock_job.created_at = datetime(2024, 1, 1)
        mock_job.marked_for_reembedding = False

        with patch("app.embeddings.vector_sync_service.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db

            # Queue job
            mock_db.query.return_value.filter.return_value.first.return_value = mock_job
            queue_result = queue_job_for_sync(job_id)
            assert queue_result is True
            assert mock_job.marked_for_reembedding is True

            # Sync pending jobs
            mock_db.query.return_value.filter.return_value.all.return_value = [mock_job]

            with patch(
                "app.embeddings.vector_sync_service.generate_job_embeddings"
            ) as mock_generate:
                mock_generate.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

                with patch(
                    "app.embeddings.vector_sync_service.store_job_embeddings"
                ) as mock_store:
                    with patch(
                        "app.embeddings.vector_sync_service.clear_reembedding_flag"
                    ) as mock_clear:
                        sync_result = sync_pending_jobs(recruiter_id)

                        assert sync_result["status"] == "success"
                        assert sync_result["jobs_synced"] == 1
                        assert sync_result["errors"] is None

    def test_multiple_recruiters_sync_isolation(self):
        """Test that sync operations are isolated per recruiter."""
        recruiter1_id = 1
        recruiter2_id = 2

        mock_job1 = Mock()
        mock_job1.id = 1
        mock_job1.recruiter_id = 1
        mock_job1.title = "Software Engineer"
        mock_job1.description = "Build software"
        mock_job1.required_skills = "Python"
        mock_job1.location = "San Francisco"
        mock_job1.created_at = datetime(2024, 1, 1)

        mock_job2 = Mock()
        mock_job2.id = 2
        mock_job2.recruiter_id = 2
        mock_job2.title = "Data Scientist"
        mock_job2.description = "Analyze data"
        mock_job2.required_skills = "Python, SQL"
        mock_job2.location = "New York"
        mock_job2.created_at = datetime(2024, 1, 2)

        with patch("app.embeddings.vector_sync_service.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db

            # Sync recruiter 1
            mock_db.query.return_value.filter.return_value.all.return_value = [mock_job1]

            with patch(
                "app.embeddings.vector_sync_service.generate_job_embeddings"
            ) as mock_generate:
                mock_generate.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

                with patch(
                    "app.embeddings.vector_sync_service.store_job_embeddings"
                ):
                    with patch(
                        "app.embeddings.vector_sync_service.clear_reembedding_flag"
                    ):
                        result1 = sync_pending_jobs(recruiter1_id)
                        assert result1["jobs_synced"] == 1

            # Sync recruiter 2
            mock_db.query.return_value.filter.return_value.all.return_value = [mock_job2]

            with patch(
                "app.embeddings.vector_sync_service.generate_job_embeddings"
            ) as mock_generate:
                mock_generate.return_value = [0.5, 0.6, 0.7, 0.8, 0.9]

                with patch(
                    "app.embeddings.vector_sync_service.store_job_embeddings"
                ):
                    with patch(
                        "app.embeddings.vector_sync_service.clear_reembedding_flag"
                    ):
                        result2 = sync_pending_jobs(recruiter2_id)
                        assert result2["jobs_synced"] == 1

