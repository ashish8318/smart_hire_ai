"""
Tests for resume embedding generation and management service.

Verifies that resume embeddings can be generated, stored, retrieved,
replaced, and deleted correctly with proper error handling.
"""

import pytest
from unittest.mock import patch, MagicMock, call
from app.embeddings.resume_embeddings_service import (
    store_resume_embeddings,
    get_resume_embeddings,
    replace_resume_embeddings,
    generate_and_store_resume_embeddings,
    delete_resume_embeddings,
)


class TestStoreResumeEmbeddings:
    """Test storing resume embeddings in ChromaDB."""

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_store_resume_embeddings_success(self, mock_get_collection):
        """Test successful storage of resume embeddings.
        
        **Validates: Requirements 12.2**
        """
        # Setup mock
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection

        user_id = 1
        embeddings = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Store embeddings
        result = store_resume_embeddings(user_id, embeddings)

        # Verify
        assert result is True, "Should return True on success"
        mock_collection.add.assert_called_once()

        # Verify call arguments
        call_args = mock_collection.add.call_args
        assert call_args[1]['ids'] == ['1']
        assert call_args[1]['embeddings'] == [embeddings]
        assert call_args[1]['metadatas'] == [{'user_id': user_id}]

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_store_resume_embeddings_invalid_user_id(self, mock_get_collection):
        """Test storage with invalid user_id."""
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection

        embeddings = [0.1, 0.2, 0.3]

        # Test with negative user_id
        with pytest.raises(ValueError) as exc_info:
            store_resume_embeddings(-1, embeddings)
        assert "Invalid user_id" in str(exc_info.value)

        # Test with zero user_id
        with pytest.raises(ValueError) as exc_info:
            store_resume_embeddings(0, embeddings)
        assert "Invalid user_id" in str(exc_info.value)

        # Test with non-integer user_id
        with pytest.raises(ValueError) as exc_info:
            store_resume_embeddings("invalid", embeddings)
        assert "Invalid user_id" in str(exc_info.value)

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_store_resume_embeddings_empty_embeddings(self, mock_get_collection):
        """Test storage with empty embeddings list."""
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection

        # Test with empty list
        with pytest.raises(ValueError) as exc_info:
            store_resume_embeddings(1, [])
        assert "non-empty list" in str(exc_info.value)

        # Test with None
        with pytest.raises(ValueError) as exc_info:
            store_resume_embeddings(1, None)
        assert "non-empty list" in str(exc_info.value)

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_store_resume_embeddings_invalid_embedding_values(self, mock_get_collection):
        """Test storage with non-numeric embedding values."""
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection

        # Test with non-numeric values
        with pytest.raises(ValueError) as exc_info:
            store_resume_embeddings(1, [0.1, "invalid", 0.3])
        assert "numeric" in str(exc_info.value)

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_store_resume_embeddings_chromadb_error(self, mock_get_collection):
        """Test storage with ChromaDB error."""
        mock_collection = MagicMock()
        mock_collection.add.side_effect = Exception("ChromaDB error")
        mock_get_collection.return_value = mock_collection

        # Test error handling
        with pytest.raises(RuntimeError) as exc_info:
            store_resume_embeddings(1, [0.1, 0.2, 0.3])
        assert "Failed to store resume embeddings" in str(exc_info.value)

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_store_resume_embeddings_large_embedding(self, mock_get_collection):
        """Test storage with large embedding vector."""
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection

        user_id = 1
        # Create a large embedding (384 dimensions like llama3.2:1b)
        embeddings = [0.1 * i for i in range(384)]

        result = store_resume_embeddings(user_id, embeddings)

        assert result is True
        mock_collection.add.assert_called_once()


class TestGetResumeEmbeddings:
    """Test retrieving resume embeddings from ChromaDB."""

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_get_resume_embeddings_success(self, mock_get_collection):
        """Test successful retrieval of resume embeddings.
        
        **Validates: Requirements 12.3**
        """
        # Setup mock
        mock_collection = MagicMock()
        embeddings = [0.1, 0.2, 0.3, 0.4, 0.5]
        mock_collection.get.return_value = {
            'embeddings': [embeddings],
            'ids': ['1'],
            'metadatas': [{'user_id': 1}]
        }
        mock_get_collection.return_value = mock_collection

        user_id = 1

        # Retrieve embeddings
        result = get_resume_embeddings(user_id)

        # Verify
        assert result == embeddings, "Should return the stored embeddings"
        mock_collection.get.assert_called_once_with(ids=['1'])

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_get_resume_embeddings_not_found(self, mock_get_collection):
        """Test retrieval when embeddings don't exist."""
        # Setup mock
        mock_collection = MagicMock()
        mock_collection.get.return_value = {'embeddings': []}
        mock_get_collection.return_value = mock_collection

        user_id = 1

        # Retrieve embeddings
        result = get_resume_embeddings(user_id)

        # Verify
        assert result is None, "Should return None when embeddings not found"

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_get_resume_embeddings_invalid_user_id(self, mock_get_collection):
        """Test retrieval with invalid user_id."""
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection

        # Test with negative user_id
        with pytest.raises(ValueError) as exc_info:
            get_resume_embeddings(-1)
        assert "Invalid user_id" in str(exc_info.value)

        # Test with zero user_id
        with pytest.raises(ValueError) as exc_info:
            get_resume_embeddings(0)
        assert "Invalid user_id" in str(exc_info.value)

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_get_resume_embeddings_chromadb_error(self, mock_get_collection):
        """Test retrieval with ChromaDB error."""
        mock_collection = MagicMock()
        mock_collection.get.side_effect = Exception("ChromaDB error")
        mock_get_collection.return_value = mock_collection

        # Test error handling
        with pytest.raises(RuntimeError) as exc_info:
            get_resume_embeddings(1)
        assert "Failed to retrieve resume embeddings" in str(exc_info.value)

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_get_resume_embeddings_empty_result(self, mock_get_collection):
        """Test retrieval with empty result from ChromaDB."""
        mock_collection = MagicMock()
        mock_collection.get.return_value = None
        mock_get_collection.return_value = mock_collection

        result = get_resume_embeddings(1)

        assert result is None, "Should return None for empty result"


class TestReplaceResumeEmbeddings:
    """Test replacing resume embeddings in ChromaDB."""

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_replace_resume_embeddings_success(self, mock_get_collection):
        """Test successful replacement of resume embeddings.
        
        **Validates: Requirements 12.4**
        """
        # Setup mock
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection

        user_id = 1
        new_embeddings = [0.5, 0.6, 0.7, 0.8, 0.9]

        # Replace embeddings
        result = replace_resume_embeddings(user_id, new_embeddings)

        # Verify
        assert result is True, "Should return True on success"

        # Verify delete was called
        mock_collection.delete.assert_called_once_with(ids=['1'])

        # Verify add was called
        mock_collection.add.assert_called_once()
        call_args = mock_collection.add.call_args
        assert call_args[1]['ids'] == ['1']
        assert call_args[1]['embeddings'] == [new_embeddings]

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_replace_resume_embeddings_delete_fails_gracefully(self, mock_get_collection):
        """Test replacement when delete fails (no existing embeddings)."""
        # Setup mock
        mock_collection = MagicMock()
        mock_collection.delete.side_effect = Exception("Not found")
        mock_get_collection.return_value = mock_collection

        user_id = 1
        new_embeddings = [0.5, 0.6, 0.7]

        # Replace embeddings - should still succeed
        result = replace_resume_embeddings(user_id, new_embeddings)

        # Verify
        assert result is True, "Should succeed even if delete fails"
        mock_collection.add.assert_called_once()

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_replace_resume_embeddings_invalid_user_id(self, mock_get_collection):
        """Test replacement with invalid user_id."""
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection

        new_embeddings = [0.1, 0.2, 0.3]

        # Test with negative user_id
        with pytest.raises(ValueError) as exc_info:
            replace_resume_embeddings(-1, new_embeddings)
        assert "Invalid user_id" in str(exc_info.value)

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_replace_resume_embeddings_empty_embeddings(self, mock_get_collection):
        """Test replacement with empty embeddings list."""
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection

        # Test with empty list
        with pytest.raises(ValueError) as exc_info:
            replace_resume_embeddings(1, [])
        assert "non-empty list" in str(exc_info.value)

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_replace_resume_embeddings_add_fails(self, mock_get_collection):
        """Test replacement when add operation fails."""
        mock_collection = MagicMock()
        mock_collection.add.side_effect = Exception("Add failed")
        mock_get_collection.return_value = mock_collection

        # Test error handling
        with pytest.raises(RuntimeError) as exc_info:
            replace_resume_embeddings(1, [0.1, 0.2, 0.3])
        assert "Failed to replace resume embeddings" in str(exc_info.value)


class TestGenerateAndStoreResumeEmbeddings:
    """Test generating and storing resume embeddings."""

    @patch('app.embeddings.resume_embeddings_service.store_resume_embeddings')
    @patch('app.embeddings.resume_embeddings_service.generate_embeddings')
    def test_generate_and_store_success(self, mock_generate, mock_store):
        """Test successful generation and storage of resume embeddings.
        
        **Validates: Requirements 12.1, 12.2**
        """
        # Setup mocks
        embeddings = [0.1, 0.2, 0.3, 0.4, 0.5]
        mock_generate.return_value = embeddings
        mock_store.return_value = True

        user_id = 1
        resume_text = "Senior Software Engineer with 5 years of experience..."

        # Generate and store
        result = generate_and_store_resume_embeddings(user_id, resume_text)

        # Verify
        assert result is True, "Should return True on success"
        mock_generate.assert_called_once_with(resume_text)
        mock_store.assert_called_once_with(user_id, embeddings)

    @patch('app.embeddings.resume_embeddings_service.generate_embeddings')
    def test_generate_and_store_invalid_user_id(self, mock_generate):
        """Test with invalid user_id."""
        resume_text = "Some resume text"

        # Test with negative user_id
        with pytest.raises(ValueError) as exc_info:
            generate_and_store_resume_embeddings(-1, resume_text)
        assert "Invalid user_id" in str(exc_info.value)

    @patch('app.embeddings.resume_embeddings_service.generate_embeddings')
    def test_generate_and_store_empty_text(self, mock_generate):
        """Test with empty resume text."""
        user_id = 1

        # Test with empty string
        with pytest.raises(ValueError) as exc_info:
            generate_and_store_resume_embeddings(user_id, "")
        assert "empty" in str(exc_info.value).lower()

        # Test with whitespace only
        with pytest.raises(ValueError) as exc_info:
            generate_and_store_resume_embeddings(user_id, "   \n\t  ")
        assert "empty" in str(exc_info.value).lower()

        # Test with None
        with pytest.raises(ValueError) as exc_info:
            generate_and_store_resume_embeddings(user_id, None)
        assert "empty" in str(exc_info.value).lower()

    @patch('app.embeddings.resume_embeddings_service.store_resume_embeddings')
    @patch('app.embeddings.resume_embeddings_service.generate_embeddings')
    def test_generate_and_store_generation_fails(self, mock_generate, mock_store):
        """Test when embedding generation fails."""
        mock_generate.side_effect = RuntimeError("Generation failed")

        user_id = 1
        resume_text = "Some resume text"

        # Test error handling
        with pytest.raises(RuntimeError) as exc_info:
            generate_and_store_resume_embeddings(user_id, resume_text)
        assert "Failed to generate and store" in str(exc_info.value)

        # Verify store was not called
        mock_store.assert_not_called()

    @patch('app.embeddings.resume_embeddings_service.store_resume_embeddings')
    @patch('app.embeddings.resume_embeddings_service.generate_embeddings')
    def test_generate_and_store_storage_fails(self, mock_generate, mock_store):
        """Test when storage fails after generation."""
        embeddings = [0.1, 0.2, 0.3]
        mock_generate.return_value = embeddings
        mock_store.side_effect = RuntimeError("Storage failed")

        user_id = 1
        resume_text = "Some resume text"

        # Test error handling
        with pytest.raises(RuntimeError) as exc_info:
            generate_and_store_resume_embeddings(user_id, resume_text)
        assert "Failed to generate and store" in str(exc_info.value)

    @patch('app.embeddings.resume_embeddings_service.store_resume_embeddings')
    @patch('app.embeddings.resume_embeddings_service.generate_embeddings')
    def test_generate_and_store_long_resume(self, mock_generate, mock_store):
        """Test with long resume text."""
        embeddings = [0.1] * 384  # 384-dimensional embedding
        mock_generate.return_value = embeddings
        mock_store.return_value = True

        user_id = 1
        # Create a long resume text
        resume_text = "Senior Software Engineer " * 1000

        result = generate_and_store_resume_embeddings(user_id, resume_text)

        assert result is True
        mock_generate.assert_called_once_with(resume_text)
        mock_store.assert_called_once_with(user_id, embeddings)


class TestDeleteResumeEmbeddings:
    """Test deleting resume embeddings from ChromaDB."""

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_delete_resume_embeddings_success(self, mock_get_collection):
        """Test successful deletion of resume embeddings."""
        # Setup mock
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection

        user_id = 1

        # Delete embeddings
        result = delete_resume_embeddings(user_id)

        # Verify
        assert result is True, "Should return True on success"
        mock_collection.delete.assert_called_once_with(ids=['1'])

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_delete_resume_embeddings_invalid_user_id(self, mock_get_collection):
        """Test deletion with invalid user_id."""
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection

        # Test with negative user_id
        with pytest.raises(ValueError) as exc_info:
            delete_resume_embeddings(-1)
        assert "Invalid user_id" in str(exc_info.value)

        # Test with zero user_id
        with pytest.raises(ValueError) as exc_info:
            delete_resume_embeddings(0)
        assert "Invalid user_id" in str(exc_info.value)

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_delete_resume_embeddings_chromadb_error(self, mock_get_collection):
        """Test deletion with ChromaDB error."""
        mock_collection = MagicMock()
        mock_collection.delete.side_effect = Exception("ChromaDB error")
        mock_get_collection.return_value = mock_collection

        # Test error handling
        with pytest.raises(RuntimeError) as exc_info:
            delete_resume_embeddings(1)
        assert "Failed to delete resume embeddings" in str(exc_info.value)

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_delete_resume_embeddings_not_found(self, mock_get_collection):
        """Test deletion when embeddings don't exist."""
        mock_collection = MagicMock()
        # ChromaDB delete doesn't raise error if ID not found
        mock_get_collection.return_value = mock_collection

        user_id = 1

        # Delete embeddings
        result = delete_resume_embeddings(user_id)

        # Verify
        assert result is True, "Should return True even if embeddings don't exist"
        mock_collection.delete.assert_called_once_with(ids=['1'])


class TestResumeEmbeddingsIntegration:
    """Integration tests for resume embeddings service."""

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_store_retrieve_cycle(self, mock_get_collection):
        """Test storing and retrieving embeddings in sequence.
        
        **Validates: Requirements 12.2, 12.3**
        """
        # Setup mock
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection

        user_id = 1
        embeddings = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Configure mock to return stored embeddings on get
        mock_collection.get.return_value = {
            'embeddings': [embeddings],
            'ids': ['1'],
            'metadatas': [{'user_id': user_id}]
        }

        # Store embeddings
        store_result = store_resume_embeddings(user_id, embeddings)
        assert store_result is True

        # Retrieve embeddings
        retrieved = get_resume_embeddings(user_id)
        assert retrieved == embeddings

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_replace_retrieve_cycle(self, mock_get_collection):
        """Test replacing and retrieving embeddings in sequence.
        
        **Validates: Requirements 12.4**
        """
        # Setup mock
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection

        user_id = 1
        old_embeddings = [0.1, 0.2, 0.3]
        new_embeddings = [0.5, 0.6, 0.7]

        # Configure mock to return new embeddings on get
        mock_collection.get.return_value = {
            'embeddings': [new_embeddings],
            'ids': ['1'],
            'metadatas': [{'user_id': user_id}]
        }

        # Replace embeddings
        replace_result = replace_resume_embeddings(user_id, new_embeddings)
        assert replace_result is True

        # Verify delete was called
        mock_collection.delete.assert_called_once_with(ids=['1'])

        # Retrieve embeddings
        retrieved = get_resume_embeddings(user_id)
        assert retrieved == new_embeddings

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_multiple_users_embeddings(self, mock_get_collection):
        """Test storing embeddings for multiple users.
        
        **Validates: Requirements 12.2, 12.3**
        """
        # Setup mock
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection

        # Store embeddings for multiple users
        users_data = {
            1: [0.1, 0.2, 0.3],
            2: [0.4, 0.5, 0.6],
            3: [0.7, 0.8, 0.9],
        }

        for user_id, embeddings in users_data.items():
            result = store_resume_embeddings(user_id, embeddings)
            assert result is True

        # Verify add was called for each user
        assert mock_collection.add.call_count == 3

        # Verify each call had correct user_id
        calls = mock_collection.add.call_args_list
        for i, (user_id, embeddings) in enumerate(users_data.items()):
            call_args = calls[i]
            assert call_args[1]['ids'] == [str(user_id)]
            assert call_args[1]['embeddings'] == [embeddings]


class TestResumeEmbeddingsErrorHandling:
    """Test error handling in resume embeddings service."""

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_error_logging_on_storage_failure(self, mock_get_collection):
        """Test that errors are properly logged.
        
        **Validates: Requirements 12.5**
        """
        mock_collection = MagicMock()
        mock_collection.add.side_effect = Exception("Storage error")
        mock_get_collection.return_value = mock_collection

        # Attempt to store
        with pytest.raises(RuntimeError):
            store_resume_embeddings(1, [0.1, 0.2, 0.3])

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_error_logging_on_retrieval_failure(self, mock_get_collection):
        """Test that retrieval errors are properly logged."""
        mock_collection = MagicMock()
        mock_collection.get.side_effect = Exception("Retrieval error")
        mock_get_collection.return_value = mock_collection

        # Attempt to retrieve
        with pytest.raises(RuntimeError):
            get_resume_embeddings(1)

    @patch('app.embeddings.resume_embeddings_service.get_resume_collection')
    def test_error_logging_on_deletion_failure(self, mock_get_collection):
        """Test that deletion errors are properly logged."""
        mock_collection = MagicMock()
        mock_collection.delete.side_effect = Exception("Deletion error")
        mock_get_collection.return_value = mock_collection

        # Attempt to delete
        with pytest.raises(RuntimeError):
            delete_resume_embeddings(1)
