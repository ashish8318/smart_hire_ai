"""
Tests for ChromaDB connection and collection management.

Verifies that ChromaDB client initialization, collection creation,
and connectivity work correctly.
"""

import pytest
from unittest.mock import patch, MagicMock
from app.embeddings import (
    initialize_chromadb_client,
    get_chromadb_client,
    get_or_create_resume_collection,
    get_or_create_job_collection,
    get_resume_collection,
    get_job_collection,
    test_chromadb_connectivity,
    close_chromadb_connection,
)
from app.embeddings.chromadb_client import (
    _chroma_client,
    _resume_collection,
    _job_collection,
)


class TestChromaDBClientInitialization:
    """Test ChromaDB client initialization."""

    def setup_method(self):
        """Reset global state before each test."""
        # Reset global instances
        import app.embeddings.chromadb_client as chroma_module
        chroma_module._chroma_client = None
        chroma_module._resume_collection = None
        chroma_module._job_collection = None

    def teardown_method(self):
        """Clean up after each test."""
        close_chromadb_connection()

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_initialize_chromadb_client_success(self, mock_http_client):
        """Test successful ChromaDB client initialization."""
        # Setup mock
        mock_client = MagicMock()
        mock_http_client.return_value = mock_client

        # Initialize client
        client = initialize_chromadb_client()

        # Verify
        assert client is not None, "Client should be initialized"
        mock_http_client.assert_called_once()
        mock_client.heartbeat.assert_called_once()

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_initialize_chromadb_client_connection_error(self, mock_http_client):
        """Test ChromaDB client initialization with connection error."""
        # Setup mock to raise exception
        mock_http_client.side_effect = ConnectionError("Connection refused")

        # Attempt to initialize
        with pytest.raises(RuntimeError) as exc_info:
            initialize_chromadb_client()

        assert "Failed to connect to ChromaDB" in str(exc_info.value)

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_get_chromadb_client_returns_existing(self, mock_http_client):
        """Test that get_chromadb_client returns existing client."""
        # Setup mock
        mock_client = MagicMock()
        mock_http_client.return_value = mock_client

        # Initialize first client
        client1 = initialize_chromadb_client()

        # Get client again
        client2 = get_chromadb_client()

        # Verify same instance is returned
        assert client1 is client2, "Should return same client instance"
        # HttpClient should only be called once
        mock_http_client.assert_called_once()

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_get_chromadb_client_initializes_if_needed(self, mock_http_client):
        """Test that get_chromadb_client initializes if not already done."""
        # Setup mock
        mock_client = MagicMock()
        mock_http_client.return_value = mock_client

        # Get client without prior initialization
        client = get_chromadb_client()

        # Verify
        assert client is not None, "Client should be initialized"
        mock_http_client.assert_called_once()


class TestChromaDBCollections:
    """Test ChromaDB collection creation and retrieval."""

    def setup_method(self):
        """Reset global state before each test."""
        import app.embeddings.chromadb_client as chroma_module
        chroma_module._chroma_client = None
        chroma_module._resume_collection = None
        chroma_module._job_collection = None

    def teardown_method(self):
        """Clean up after each test."""
        close_chromadb_connection()

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_get_or_create_resume_collection(self, mock_http_client):
        """Test resume collection creation."""
        # Setup mock
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.name = "resume_embeddings"
        mock_client.get_or_create_collection.return_value = mock_collection
        mock_http_client.return_value = mock_client

        # Get or create collection
        collection = get_or_create_resume_collection()

        # Verify
        assert collection is not None, "Collection should be created"
        assert collection.name == "resume_embeddings"
        mock_client.get_or_create_collection.assert_called_once()

        # Verify collection parameters
        call_args = mock_client.get_or_create_collection.call_args
        assert call_args[1]['name'] == "resume_embeddings"
        assert 'metadata' in call_args[1]
        metadata = call_args[1]['metadata']
        assert metadata['embedding_dimension'] == 384
        assert metadata['hnsw:space'] == 'cosine'

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_get_or_create_job_collection(self, mock_http_client):
        """Test job collection creation."""
        # Setup mock
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.name = "job_embeddings"
        mock_client.get_or_create_collection.return_value = mock_collection
        mock_http_client.return_value = mock_client

        # Get or create collection
        collection = get_or_create_job_collection()

        # Verify
        assert collection is not None, "Collection should be created"
        assert collection.name == "job_embeddings"
        mock_client.get_or_create_collection.assert_called_once()

        # Verify collection parameters
        call_args = mock_client.get_or_create_collection.call_args
        assert call_args[1]['name'] == "job_embeddings"
        assert 'metadata' in call_args[1]
        metadata = call_args[1]['metadata']
        assert metadata['embedding_dimension'] == 384
        assert metadata['hnsw:space'] == 'cosine'

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_get_resume_collection_returns_existing(self, mock_http_client):
        """Test that get_resume_collection returns existing collection."""
        # Setup mock
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.name = "resume_embeddings"
        mock_client.get_or_create_collection.return_value = mock_collection
        mock_http_client.return_value = mock_client

        # Get collection twice
        collection1 = get_resume_collection()
        collection2 = get_resume_collection()

        # Verify same instance is returned
        assert collection1 is collection2, "Should return same collection instance"
        # get_or_create_collection should only be called once
        mock_client.get_or_create_collection.assert_called_once()

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_get_job_collection_returns_existing(self, mock_http_client):
        """Test that get_job_collection returns existing collection."""
        # Setup mock
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.name = "job_embeddings"
        mock_client.get_or_create_collection.return_value = mock_collection
        mock_http_client.return_value = mock_client

        # Get collection twice
        collection1 = get_job_collection()
        collection2 = get_job_collection()

        # Verify same instance is returned
        assert collection1 is collection2, "Should return same collection instance"
        # get_or_create_collection should only be called once
        mock_client.get_or_create_collection.assert_called_once()

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_collection_creation_error_handling(self, mock_http_client):
        """Test error handling during collection creation."""
        # Setup mock to raise exception
        mock_client = MagicMock()
        mock_client.get_or_create_collection.side_effect = Exception("Collection creation failed")
        mock_http_client.return_value = mock_client

        # Attempt to create collection
        with pytest.raises(RuntimeError) as exc_info:
            get_or_create_resume_collection()

        assert "Failed to get or create resume_embeddings collection" in str(exc_info.value)


class TestChromaDBConnectivity:
    """Test ChromaDB connectivity verification."""

    def setup_method(self):
        """Reset global state before each test."""
        import app.embeddings.chromadb_client as chroma_module
        chroma_module._chroma_client = None
        chroma_module._resume_collection = None
        chroma_module._job_collection = None

    def teardown_method(self):
        """Clean up after each test."""
        close_chromadb_connection()

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_chromadb_connectivity_success(self, mock_http_client):
        """Test successful ChromaDB connectivity test."""
        # Setup mock
        mock_client = MagicMock()
        mock_resume_collection = MagicMock()
        mock_resume_collection.name = "resume_embeddings"
        mock_job_collection = MagicMock()
        mock_job_collection.name = "job_embeddings"

        def get_or_create_side_effect(name, **kwargs):
            if name == "resume_embeddings":
                return mock_resume_collection
            elif name == "job_embeddings":
                return mock_job_collection

        mock_client.get_or_create_collection.side_effect = get_or_create_side_effect
        mock_http_client.return_value = mock_client

        # Test connectivity
        result = test_chromadb_connectivity()

        # Verify
        assert result is True, "Connectivity test should pass"
        mock_client.heartbeat.assert_called()

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_chromadb_connectivity_failure(self, mock_http_client):
        """Test ChromaDB connectivity test failure."""
        # Setup mock to raise exception
        mock_http_client.side_effect = ConnectionError("Connection refused")

        # Test connectivity
        with pytest.raises(RuntimeError) as exc_info:
            test_chromadb_connectivity()

        assert "ChromaDB connectivity test failed" in str(exc_info.value)

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_chromadb_connectivity_heartbeat_failure(self, mock_http_client):
        """Test ChromaDB connectivity test with heartbeat failure."""
        # Setup mock
        mock_client = MagicMock()
        mock_client.heartbeat.side_effect = Exception("Heartbeat failed")
        mock_http_client.return_value = mock_client

        # Test connectivity
        with pytest.raises(RuntimeError) as exc_info:
            test_chromadb_connectivity()

        assert "ChromaDB connectivity test failed" in str(exc_info.value)


class TestChromaDBConnectionManagement:
    """Test ChromaDB connection lifecycle management."""

    def setup_method(self):
        """Reset global state before each test."""
        import app.embeddings.chromadb_client as chroma_module
        chroma_module._chroma_client = None
        chroma_module._resume_collection = None
        chroma_module._job_collection = None

    def teardown_method(self):
        """Clean up after each test."""
        close_chromadb_connection()

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_close_chromadb_connection(self, mock_http_client):
        """Test closing ChromaDB connection."""
        # Setup mock
        mock_client = MagicMock()
        mock_http_client.return_value = mock_client

        # Initialize client
        initialize_chromadb_client()

        # Verify client is initialized
        import app.embeddings.chromadb_client as chroma_module
        assert chroma_module._chroma_client is not None

        # Close connection
        close_chromadb_connection()

        # Verify client is reset
        assert chroma_module._chroma_client is None
        assert chroma_module._resume_collection is None
        assert chroma_module._job_collection is None

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_close_chromadb_connection_error_handling(self, mock_http_client):
        """Test error handling when closing connection."""
        # Setup mock
        mock_client = MagicMock()
        mock_http_client.return_value = mock_client

        # Initialize client
        initialize_chromadb_client()

        # Close connection should not raise even if there's an error
        close_chromadb_connection()

        # Verify client is reset
        import app.embeddings.chromadb_client as chroma_module
        assert chroma_module._chroma_client is None


class TestChromaDBConfiguration:
    """Test ChromaDB configuration from environment."""

    def setup_method(self):
        """Reset global state before each test."""
        import app.embeddings.chromadb_client as chroma_module
        chroma_module._chroma_client = None
        chroma_module._resume_collection = None
        chroma_module._job_collection = None

    def teardown_method(self):
        """Clean up after each test."""
        close_chromadb_connection()

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    @patch('app.embeddings.chromadb_client.settings')
    def test_chromadb_uses_config_settings(self, mock_settings, mock_http_client):
        """Test that ChromaDB client uses configuration settings."""
        # Setup mock settings
        mock_settings.chromadb_host = "test-host"
        mock_settings.chromadb_port = 9999
        mock_settings.chromadb_url = "http://test-host:9999"

        # Setup mock client
        mock_client = MagicMock()
        mock_http_client.return_value = mock_client

        # Initialize client
        initialize_chromadb_client()

        # Verify HttpClient was called with correct parameters
        mock_http_client.assert_called_once_with(
            host="test-host",
            port=9999,
        )

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_resume_collection_metadata(self, mock_http_client):
        """Test resume collection has correct metadata."""
        # Setup mock
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.name = "resume_embeddings"
        mock_client.get_or_create_collection.return_value = mock_collection
        mock_http_client.return_value = mock_client

        # Get collection
        get_or_create_resume_collection()

        # Verify metadata
        call_args = mock_client.get_or_create_collection.call_args
        metadata = call_args[1]['metadata']

        assert metadata['embedding_dimension'] == 384
        assert metadata['hnsw:space'] == 'cosine'
        assert 'description' in metadata

    @patch('app.embeddings.chromadb_client.chromadb.HttpClient')
    def test_job_collection_metadata(self, mock_http_client):
        """Test job collection has correct metadata."""
        # Setup mock
        mock_client = MagicMock()
        mock_collection = MagicMock()
        mock_collection.name = "job_embeddings"
        mock_client.get_or_create_collection.return_value = mock_collection
        mock_http_client.return_value = mock_client

        # Get collection
        get_or_create_job_collection()

        # Verify metadata
        call_args = mock_client.get_or_create_collection.call_args
        metadata = call_args[1]['metadata']

        assert metadata['embedding_dimension'] == 384
        assert metadata['hnsw:space'] == 'cosine'
        assert 'description' in metadata
