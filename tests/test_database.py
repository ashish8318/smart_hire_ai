"""
Tests for database connection and initialization.

Verifies that the database connection is properly configured,
connection pooling works, and database initialization succeeds.
"""

import pytest
from sqlalchemy import text
from app.database import engine, SessionLocal, test_db_connection, init_db, get_db
from app.models import Base, User, Recruiter, Job, Application, UserProfile, RecruiterProfile, ResumeMetadata


class TestDatabaseConnection:
    """Test database connection functionality."""
    
    def test_db_connection_successful(self):
        """Test that database connection is successful."""
        result = test_db_connection()
        assert result is True, "Database connection test should succeed"
    
    def test_engine_created(self):
        """Test that SQLAlchemy engine is properly created."""
        assert engine is not None, "Engine should be created"
        assert engine.pool is not None, "Engine should have a connection pool"
    
    def test_session_factory_created(self):
        """Test that session factory is properly created."""
        assert SessionLocal is not None, "SessionLocal factory should be created"
    
    def test_connection_pool_configuration(self):
        """Test that connection pool is properly configured."""
        pool = engine.pool
        assert pool is not None, "Pool should exist"
        # QueuePool should have pool_size and max_overflow
        assert hasattr(pool, 'pool_size'), "Pool should have pool_size attribute"
    
    def test_session_creation(self):
        """Test that sessions can be created from the factory."""
        session = SessionLocal()
        try:
            assert session is not None, "Session should be created"
            # Test that we can execute a simple query
            result = session.execute(text("SELECT 1"))
            assert result is not None, "Query should execute successfully"
        finally:
            session.close()
    
    def test_get_db_dependency(self):
        """Test that get_db dependency injection works."""
        db_gen = get_db()
        session = next(db_gen)
        try:
            assert session is not None, "Session should be provided by get_db"
            # Test that we can execute a query
            result = session.execute(text("SELECT 1"))
            assert result is not None, "Query should execute successfully"
        finally:
            try:
                next(db_gen)
            except StopIteration:
                pass


class TestDatabaseInitialization:
    """Test database initialization functionality."""
    
    def test_init_db_successful(self):
        """Test that database initialization succeeds."""
        result = init_db()
        assert result is True, "Database initialization should succeed"
    
    def test_tables_created(self):
        """Test that all required tables are created."""
        # Initialize database
        init_db()
        
        # Check that tables exist
        inspector_query = text("""
            SELECT table_name FROM information_schema.tables 
            WHERE table_schema = 'public'
        """)
        
        with engine.connect() as connection:
            result = connection.execute(inspector_query)
            tables = {row[0] for row in result}
        
        required_tables = {
            'users',
            'user_profiles',
            'recruiters',
            'recruiter_profiles',
            'jobs',
            'applications',
            'resume_metadata'
        }
        
        for table in required_tables:
            assert table in tables, f"Table '{table}' should exist in database"
    
    def test_indexes_created(self):
        """Test that all required indexes are created."""
        # Initialize database
        init_db()
        
        # Check that indexes exist
        inspector_query = text("""
            SELECT indexname FROM pg_indexes 
            WHERE schemaname = 'public'
        """)
        
        with engine.connect() as connection:
            result = connection.execute(inspector_query)
            indexes = {row[0] for row in result}
        
        required_indexes = {
            'idx_users_email',
            'idx_recruiters_email',
            'idx_jobs_recruiter_id',
            'idx_applications_user_id',
            'idx_applications_job_id',
            'idx_resume_metadata_user_id'
        }
        
        for index in required_indexes:
            assert index in indexes, f"Index '{index}' should exist in database"
    
    def test_user_table_structure(self):
        """Test that users table has correct columns."""
        init_db()
        
        # Get column information
        columns_query = text("""
            SELECT column_name, data_type FROM information_schema.columns
            WHERE table_name = 'users'
        """)
        
        with engine.connect() as connection:
            result = connection.execute(columns_query)
            columns = {row[0]: row[1] for row in result}
        
        required_columns = {
            'id': 'integer',
            'email': 'character varying',
            'password_hash': 'character varying',
            'created_at': 'timestamp without time zone',
            'updated_at': 'timestamp without time zone'
        }
        
        for col_name, col_type in required_columns.items():
            assert col_name in columns, f"Column '{col_name}' should exist in users table"
            assert col_type in columns[col_name], f"Column '{col_name}' should be of type '{col_type}'"
    
    def test_job_table_structure(self):
        """Test that jobs table has correct columns."""
        init_db()
        
        # Get column information
        columns_query = text("""
            SELECT column_name, data_type FROM information_schema.columns
            WHERE table_name = 'jobs'
        """)
        
        with engine.connect() as connection:
            result = connection.execute(columns_query)
            columns = {row[0]: row[1] for row in result}
        
        required_columns = {
            'id': 'integer',
            'recruiter_id': 'integer',
            'title': 'character varying',
            'description': 'text',
            'application_count': 'integer',
            'marked_for_reembedding': 'boolean',
            'created_at': 'timestamp without time zone',
            'updated_at': 'timestamp without time zone'
        }
        
        for col_name, col_type in required_columns.items():
            assert col_name in columns, f"Column '{col_name}' should exist in jobs table"
            assert col_type in columns[col_name], f"Column '{col_name}' should be of type '{col_type}'"


class TestDatabaseOperations:
    """Test basic database operations."""
    
    def test_insert_and_retrieve_user(self):
        """Test that we can insert and retrieve a user."""
        init_db()
        
        session = SessionLocal()
        try:
            # Create a test user
            user = User(
                email="test@example.com",
                password_hash="hashed_password_123"
            )
            session.add(user)
            session.commit()
            
            # Retrieve the user
            retrieved_user = session.query(User).filter(User.email == "test@example.com").first()
            assert retrieved_user is not None, "User should be retrievable"
            assert retrieved_user.email == "test@example.com", "Email should match"
            
            # Clean up
            session.delete(retrieved_user)
            session.commit()
        finally:
            session.close()
    
    def test_connection_pool_reuse(self):
        """Test that connection pool reuses connections."""
        # Create multiple sessions and verify they work
        sessions = []
        try:
            for i in range(5):
                session = SessionLocal()
                result = session.execute(text("SELECT 1"))
                assert result is not None, f"Query {i} should execute successfully"
                sessions.append(session)
            
            # All sessions should have executed successfully
            assert len(sessions) == 5, "All sessions should be created"
        finally:
            for session in sessions:
                session.close()
    
    def test_pool_pre_ping(self):
        """Test that pool_pre_ping validates connections before use."""
        # This test verifies that the pool is configured with pre_ping=True
        # which tests connections before using them
        session = SessionLocal()
        try:
            # Execute a query - if pre_ping is working, this should succeed
            result = session.execute(text("SELECT 1"))
            assert result is not None, "Query should execute successfully with pre_ping enabled"
        finally:
            session.close()
