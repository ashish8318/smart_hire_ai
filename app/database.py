"""
Async database connection and session management using SQLModel.

Simple, clean async database setup with SQLAlchemy and asyncpg.
"""

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import SQLModel
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Create async engine
engine = create_async_engine(
    settings.database_url,
    echo=False,
    future=True,
    pool_size=10,
    max_overflow=20,
)

# Create async session maker
async_session = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_session() -> AsyncSession:
    """
    Get an async database session.
    
    Used as a dependency in FastAPI routes.
    
    Yields:
        AsyncSession: Database session
    """
    async with async_session() as session:
        yield session


async def init_db():
    """
    Initialize database by creating all tables.
    
    Called on application startup.
    Imports all models to register them with SQLModel.
    """
    try:
        logger.info("Initializing database...")
        
        # Import all models to register them with SQLModel
        from app.models import (
            User, UserProfile, Recruiter, RecruiterProfile,
            Job, ResumeMetadata, Application
        )
        
        async with engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)
        logger.info("✓ Database initialized successfully")
        return True
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}", exc_info=True)
        return False


async def test_db_connection() -> bool:
    """
    Test database connection.
    
    Returns:
        True if connection successful, False otherwise
    """
    try:
        logger.info("Testing database connection...")
        from sqlalchemy import text
        async with async_session() as session:
            await session.execute(text("SELECT 1"))
        logger.info("✓ Database connection successful")
        return True
    except Exception as e:
        logger.error(f"Database connection test failed: {str(e)}", exc_info=True)
        return False


async def close_db():
    """
    Close database connection.
    
    Called on application shutdown.
    """
    try:
        logger.info("Closing database connection...")
        await engine.dispose()
        logger.info("✓ Database connection closed")
    except Exception as e:
        logger.error(f"Error closing database: {str(e)}", exc_info=True)


# Compatibility alias for routes that use get_db
get_db = get_session

# Compatibility alias for services that use SessionLocal
# This is a temporary compatibility layer - should be migrated to async
SessionLocal = async_session
