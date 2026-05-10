"""
Main FastAPI application for Smart Hire AI.

Simple, clean async application using SQLModel and FastAPI.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db, test_db_connection, close_db
from app.utils.logger import get_logger

logger = get_logger(__name__)


# ============================================================================
# Lifespan Events
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application lifespan (startup and shutdown).
    """
    # Startup
    logger.info("Starting Smart Hire AI application...")
    
    try:
        # Test database connection
        logger.info("Testing database connection...")
        if not await test_db_connection():
            logger.error("Database connection test failed")
            raise RuntimeError("Failed to connect to database")
        logger.info("✓ Database connection successful")
        
        # Initialize database
        logger.info("Initializing database schema...")
        if not await init_db():
            logger.error("Database initialization failed")
            raise RuntimeError("Failed to initialize database")
        logger.info("✓ Database schema initialized")
        
        logger.info("✓ Application startup completed successfully")
        
    except Exception as e:
        logger.error(f"Application startup failed: {str(e)}", exc_info=True)
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Smart Hire AI application...")
    try:
        await close_db()
        logger.info("✓ Application shutdown completed successfully")
    except Exception as e:
        logger.error(f"Error during application shutdown: {str(e)}", exc_info=True)


# ============================================================================
# Create FastAPI App
# ============================================================================

app = FastAPI(
    title="Smart Hire AI",
    description="AI-powered job provider platform with intelligent resume-based matching",
    version="1.0.0",
    lifespan=lifespan,
)


# ============================================================================
# Middleware
# ============================================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Routes
# ============================================================================

@app.get("/", tags=["root"])
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to Smart Hire AI",
        "description": "AI-powered job provider platform with intelligent resume-based matching",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Smart Hire AI",
        "version": "1.0.0"
    }


# Include routers
try:
    from app.auth.routes import router as auth_router
    from app.profiles.routes import router as profiles_router
    from app.jobs.routes import router as jobs_router
    from app.resumes.routes import router as resumes_router
    from app.applications.routes import router as applications_router
    
    app.include_router(auth_router)
    app.include_router(profiles_router)
    app.include_router(jobs_router)
    app.include_router(resumes_router)
    app.include_router(applications_router)
    
    logger.info("✓ All route modules loaded successfully")
except ImportError as e:
    logger.warning(f"Some route modules could not be loaded: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True,
        log_level=settings.log_level.lower()
    )
