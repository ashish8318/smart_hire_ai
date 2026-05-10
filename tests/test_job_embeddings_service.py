"""
Unit and property-based tests for job embeddings service.

Tests the job embedding generation, storage, retrieval, updating, and deletion
functionality with both specific examples and property-based testing.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from app.embeddings.job_embeddings_service import (
    generate_job_embeddings,
    store_job_embeddings,
    update_job_embeddings,
    delete_job_embeddings,
    get_job_embeddings,
)


class TestStoreJobEmbeddings:
    """Tests for store_job_embeddings function."""

    def test_store_job_embeddings_success(self):
        """Test successful storage of job embeddings."""
        job_id = 1
        embeddings = [0.1, 0.2, 0.3, 0.4, 0.5]
        metadata = {
            "job_id": 1,
            "recruiter_id": 1,
            "title": "Software Engineer",
            "location": "San Francisco",
            "created_at": "2024-01-01",
        }

        with patch("app.embeddings.job_embeddings_service.get_job_collection") as mock_collection:
            mock_chroma_collection = MagicMock()
            mock_collection.return_value = mock_chroma_collection

            result = store_job_embeddings(job_id, embeddings, metadata)

            assert result is True
            mock_chroma_collection.add.assert_called_once()
            call_args = mock_chroma_collection.add.call_args
            assert call_args[1]["ids"] == ["1"]
            assert call_args[1]["embeddings"] == [embeddings]
            assert call_args[1]["metadatas"] == [metadata]

    def test_store_job_embeddings_invalid_job_id(self):
        """Test that invalid job_id raises ValueError."""
        with pytest.raises(ValueError, match="Invalid job_id"):
            store_job_embeddings(-1, [0.1, 0.2], {"job_id": -1})

        with pytest.raises(ValueError, match="Invalid job_id"):
            store_job_embeddings(0, [0.1, 0.2], {"job_id": 0})

        with pytest.raises(ValueError, match="Invalid job_id"):
            store_job_embeddings("invalid", [0.1, 0.2], {"job_id": "invalid"})

    def test_store_job_embeddings_empty_embeddings(self):
        """Test that empty embeddings list raises ValueError."""
        with pytest.raises(ValueError, match="Embeddings must be a non-empty list"):
            store_job_embeddings(1, [], {"job_id": 1})

    def test_store_job_embeddings_invalid_embeddings_type(self):
        """Test that non-list embeddings raises ValueError."""
        with pytest.raises(ValueError, match="Embeddings must be a non-empty list"):
            store_job_embeddings(1, "not a list", {"job_id": 1})

    def test_store_job_embeddings_non_numeric_values(self):
        """Test that non-numeric embedding values raise ValueError."""
        with pytest.raises(ValueError, match="All embedding values must be numeric"):
            store_job_embeddings(1, [0.1, "invalid", 0.3], {"job_id": 1})

    def test_store_job_embeddings_invalid_metadata(self):
        """Test that invalid metadata raises ValueError."""
        with pytest.raises(ValueError, match="Metadata must be a dictionary"):
            store_job_embeddings(1, [0.1, 0.2], "not a dict")

    def test_store_job_embeddings_missing_job_id_in_metadata(self):
        """Test that missing job_id in metadata raises ValueError."""
        with pytest.raises(ValueError, match="Metadata must contain 'job_id' field"):
            store_job_embeddings(1, [0.1, 0.2], {"recruiter_id": 1})

    def test_store_job_embeddings_chromadb_error(self):
        """Test that ChromaDB errors are caught and re-raised."""
        with patch("app.embeddings.job_embeddings_service.get_job_collection") as mock_collection:
            mock_chroma_collection = MagicMock()
            mock_chroma_collection.add.side_effect = Exception("ChromaDB error")
            mock_collection.return_value = mock_chroma_collection

            with pytest.raises(RuntimeError, match="Failed to store job embeddings"):
                store_job_embeddings(
                    1,
                    [0.1, 0.2],
                    {"job_id": 1, "recruiter_id": 1},
                )


class TestUpdateJobEmbeddings:
    """Tests for update_job_embeddings function."""

    def test_update_job_embeddings_success(self):
        """Test successful update of job embeddings."""
        job_id = 1
        new_embeddings = [0.5, 0.6, 0.7, 0.8, 0.9]
        existing_metadata = {
            "job_id": 1,
            "recruiter_id": 1,
            "title": "Software Engineer",
        }

        with patch("app.embeddings.job_embeddings_service.get_job_collection") as mock_collection:
            mock_chroma_collection = MagicMock()
            mock_chroma_collection.get.return_value = {
                "embeddings": [[0.1, 0.2, 0.3, 0.4, 0.5]],
                "metadatas": [existing_metadata],
            }
            mock_collection.return_value = mock_chroma_collection

            result = update_job_embeddings(job_id, new_embeddings)

            assert result is True
            mock_chroma_collection.delete.assert_called_once_with(ids=["1"])
            mock_chroma_collection.add.assert_called_once()
            call_args = mock_chroma_collection.add.call_args
            assert call_args[1]["embeddings"] == [new_embeddings]
            assert call_args[1]["metadatas"] == [existing_metadata]

    def test_update_job_embeddings_invalid_job_id(self):
        """Test that invalid job_id raises ValueError."""
        with pytest.raises(ValueError, match="Invalid job_id"):
            update_job_embeddings(-1, [0.1, 0.2])

        with pytest.raises(ValueError, match="Invalid job_id"):
            update_job_embeddings(0, [0.1, 0.2])

    def test_update_job_embeddings_empty_embeddings(self):
        """Test that empty embeddings list raises ValueError."""
        with pytest.raises(ValueError, match="Embeddings must be a non-empty list"):
            update_job_embeddings(1, [])

    def test_update_job_embeddings_non_numeric_values(self):
        """Test that non-numeric embedding values raise ValueError."""
        with pytest.raises(ValueError, match="All embedding values must be numeric"):
            update_job_embeddings(1, [0.1, "invalid", 0.3])

    def test_update_job_embeddings_not_found(self):
        """Test that updating non-existent embeddings raises ValueError."""
        with patch("app.embeddings.job_embeddings_service.get_job_collection") as mock_collection:
            mock_chroma_collection = MagicMock()
            mock_chroma_collection.get.return_value = {"embeddings": [], "metadatas": []}
            mock_collection.return_value = mock_chroma_collection

            with pytest.raises(ValueError, match="No existing embeddings found"):
                update_job_embeddings(1, [0.1, 0.2])

    def test_update_job_embeddings_chromadb_error(self):
        """Test that ChromaDB errors are caught and re-raised."""
        with patch("app.embeddings.job_embeddings_service.get_job_collection") as mock_collection:
            mock_chroma_collection = MagicMock()
            mock_chroma_collection.get.return_value = {
                "embeddings": [[0.1, 0.2]],
                "metadatas": [{"job_id": 1}],
            }
            mock_chroma_collection.delete.side_effect = Exception("ChromaDB error")
            mock_collection.return_value = mock_chroma_collection

            with pytest.raises(RuntimeError, match="Failed to update job embeddings"):
                update_job_embeddings(1, [0.5, 0.6])


class TestDeleteJobEmbeddings:
    """Tests for delete_job_embeddings function."""

    def test_delete_job_embeddings_success(self):
        """Test successful deletion of job embeddings."""
        job_id = 1

        with patch("app.embeddings.job_embeddings_service.get_job_collection") as mock_collection:
            mock_chroma_collection = MagicMock()
            mock_collection.return_value = mock_chroma_collection

            result = delete_job_embeddings(job_id)

            assert result is True
            mock_chroma_collection.delete.assert_called_once_with(ids=["1"])

    def test_delete_job_embeddings_invalid_job_id(self):
        """Test that invalid job_id raises ValueError."""
        with pytest.raises(ValueError, match="Invalid job_id"):
            delete_job_embeddings(-1)

        with pytest.raises(ValueError, match="Invalid job_id"):
            delete_job_embeddings(0)

        with pytest.raises(ValueError, match="Invalid job_id"):
            delete_job_embeddings("invalid")

    def test_delete_job_embeddings_chromadb_error(self):
        """Test that ChromaDB errors are caught and re-raised."""
        with patch("app.embeddings.job_embeddings_service.get_job_collection") as mock_collection:
            mock_chroma_collection = MagicMock()
            mock_chroma_collection.delete.side_effect = Exception("ChromaDB error")
            mock_collection.return_value = mock_chroma_collection

            with pytest.raises(RuntimeError, match="Failed to delete job embeddings"):
                delete_job_embeddings(1)


class TestGetJobEmbeddings:
    """Tests for get_job_embeddings function."""

    def test_get_job_embeddings_success(self):
        """Test successful retrieval of job embeddings."""
        job_id = 1
        expected_embeddings = [0.1, 0.2, 0.3, 0.4, 0.5]

        with patch("app.embeddings.job_embeddings_service.get_job_collection") as mock_collection:
            mock_chroma_collection = MagicMock()
            mock_chroma_collection.get.return_value = {
                "embeddings": [expected_embeddings],
                "metadatas": [{"job_id": 1}],
            }
            mock_collection.return_value = mock_chroma_collection

            result = get_job_embeddings(job_id)

            assert result == expected_embeddings
            mock_chroma_collection.get.assert_called_once_with(ids=["1"])

    def test_get_job_embeddings_not_found(self):
        """Test that retrieving non-existent embeddings returns None."""
        job_id = 1

        with patch("app.embeddings.job_embeddings_service.get_job_collection") as mock_collection:
            mock_chroma_collection = MagicMock()
            mock_chroma_collection.get.return_value = {"embeddings": [], "metadatas": []}
            mock_collection.return_value = mock_chroma_collection

            result = get_job_embeddings(job_id)

            assert result is None

    def test_get_job_embeddings_invalid_job_id(self):
        """Test that invalid job_id raises ValueError."""
        with pytest.raises(ValueError, match="Invalid job_id"):
            get_job_embeddings(-1)

        with pytest.raises(ValueError, match="Invalid job_id"):
            get_job_embeddings(0)

    def test_get_job_embeddings_chromadb_error(self):
        """Test that ChromaDB errors are caught and re-raised."""
        with patch("app.embeddings.job_embeddings_service.get_job_collection") as mock_collection:
            mock_chroma_collection = MagicMock()
            mock_chroma_collection.get.side_effect = Exception("ChromaDB error")
            mock_collection.return_value = mock_chroma_collection

            with pytest.raises(RuntimeError, match="Failed to retrieve job embeddings"):
                get_job_embeddings(1)


class TestGenerateJobEmbeddings:
    """Tests for generate_job_embeddings function."""

    def test_generate_job_embeddings_success(self):
        """Test successful generation of job embeddings."""
        job_id = 1
        expected_embeddings = [0.1, 0.2, 0.3, 0.4, 0.5]

        mock_job = Mock()
        mock_job.id = 1
        mock_job.title = "Software Engineer"
        mock_job.description = "Build amazing software"
        mock_job.required_skills = "Python, JavaScript"

        with patch("app.database.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.first.return_value = mock_job

            with patch("app.embeddings.job_embeddings_service.generate_embeddings") as mock_generate:
                mock_generate.return_value = expected_embeddings

                result = generate_job_embeddings(job_id)

                assert result == expected_embeddings
                mock_generate.assert_called_once()
                call_args = mock_generate.call_args[0][0]
                assert "Software Engineer" in call_args
                assert "Build amazing software" in call_args
                assert "Python, JavaScript" in call_args

    def test_generate_job_embeddings_invalid_job_id(self):
        """Test that invalid job_id raises ValueError."""
        with pytest.raises(ValueError, match="Invalid job_id"):
            generate_job_embeddings(-1)

        with pytest.raises(ValueError, match="Invalid job_id"):
            generate_job_embeddings(0)

    def test_generate_job_embeddings_job_not_found(self):
        """Test that non-existent job raises ValueError."""
        with patch("app.database.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.first.return_value = None

            with pytest.raises(ValueError, match="Job with id .* not found"):
                generate_job_embeddings(1)

    def test_generate_job_embeddings_empty_job_text(self):
        """Test that job with no text content raises ValueError."""
        mock_job = Mock()
        mock_job.id = 1
        mock_job.title = ""
        mock_job.description = ""
        mock_job.required_skills = None

        with patch("app.database.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.first.return_value = mock_job

            with pytest.raises(ValueError, match="Job .* has no text content"):
                generate_job_embeddings(1)

    def test_generate_job_embeddings_embedding_error(self):
        """Test that embedding generation errors are caught and re-raised."""
        mock_job = Mock()
        mock_job.id = 1
        mock_job.title = "Software Engineer"
        mock_job.description = "Build amazing software"
        mock_job.required_skills = "Python"

        with patch("app.database.SessionLocal") as mock_session_local:
            mock_db = MagicMock()
            mock_session_local.return_value = mock_db
            mock_db.query.return_value.filter.return_value.first.return_value = mock_job

            with patch("app.embeddings.job_embeddings_service.generate_embeddings") as mock_generate:
                mock_generate.side_effect = Exception("Embedding error")

                with pytest.raises(RuntimeError, match="Failed to generate embeddings"):
                    generate_job_embeddings(1)


class TestJobEmbeddingsIntegration:
    """Integration tests for job embeddings service."""

    def test_store_and_retrieve_job_embeddings(self):
        """Test storing and retrieving job embeddings."""
        job_id = 1
        embeddings = [0.1, 0.2, 0.3, 0.4, 0.5]
        metadata = {
            "job_id": 1,
            "recruiter_id": 1,
            "title": "Software Engineer",
            "location": "San Francisco",
            "created_at": "2024-01-01",
        }

        with patch("app.embeddings.job_embeddings_service.get_job_collection") as mock_collection:
            mock_chroma_collection = MagicMock()
            mock_collection.return_value = mock_chroma_collection

            # Store embeddings
            store_result = store_job_embeddings(job_id, embeddings, metadata)
            assert store_result is True

            # Retrieve embeddings
            mock_chroma_collection.get.return_value = {
                "embeddings": [embeddings],
                "metadatas": [metadata],
            }
            retrieved = get_job_embeddings(job_id)
            assert retrieved == embeddings

    def test_store_update_delete_job_embeddings(self):
        """Test storing, updating, and deleting job embeddings."""
        job_id = 1
        original_embeddings = [0.1, 0.2, 0.3, 0.4, 0.5]
        updated_embeddings = [0.5, 0.6, 0.7, 0.8, 0.9]
        metadata = {
            "job_id": 1,
            "recruiter_id": 1,
            "title": "Software Engineer",
        }

        with patch("app.embeddings.job_embeddings_service.get_job_collection") as mock_collection:
            mock_chroma_collection = MagicMock()
            mock_collection.return_value = mock_chroma_collection

            # Store embeddings
            store_result = store_job_embeddings(job_id, original_embeddings, metadata)
            assert store_result is True

            # Update embeddings
            mock_chroma_collection.get.return_value = {
                "embeddings": [original_embeddings],
                "metadatas": [metadata],
            }
            update_result = update_job_embeddings(job_id, updated_embeddings)
            assert update_result is True

            # Delete embeddings
            delete_result = delete_job_embeddings(job_id)
            assert delete_result is True
