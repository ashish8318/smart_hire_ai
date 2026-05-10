"""
Async task processing for embeddings.

Simplified version without Celery - uses simple background processing.
"""

import asyncio
import logging
from typing import Optional, Any, Dict
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Simple task queue for background processing
_task_queue: list = []


class EmbeddingTask:
    """
    Represents an embedding generation task.
    
    Simplified version without Celery - just tracks task state.
    """
    
    def __init__(self, task_id: str, task_type: str, user_id: int, file_path: str):
        """
        Initialize an embedding task.
        
        Args:
            task_id: Unique task identifier
            task_type: Type of task (e.g., 'resume_embedding', 'job_embedding')
            user_id: User ID associated with the task
            file_path: Path to the file being processed
        """
        self.task_id = task_id
        self.task_type = task_type
        self.user_id = user_id
        self.file_path = file_path
        self.status = "pending"
        self.result = None
        self.error = None
    
    def apply_async(self, *args, **kwargs):
        """
        Queue the task for processing.
        
        In this simplified version, we just add to queue.
        In production, this would be handled by a task queue.
        """
        logger.info(f"Task {self.task_id} queued for processing")
        _task_queue.append(self)
        return self
    
    def on_retry(self, exc, task_id, args, kwargs, einfo):
        """Handle task retry."""
        logger.warning(f"Task {task_id} retrying after error: {str(exc)}")
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Handle task failure."""
        logger.error(f"Task {task_id} failed: {str(exc)}", exc_info=einfo)
        self.status = "failed"
        self.error = str(exc)
    
    def on_success(self, result, task_id, args, kwargs):
        """Handle task success."""
        logger.info(f"Task {task_id} completed successfully")
        self.status = "completed"
        self.result = result


async def process_resume_embeddings_async(user_id: int, file_path: str) -> Dict[str, Any]:
    """
    Process resume embeddings asynchronously.
    
    Simplified version - just processes synchronously in background.
    
    Args:
        user_id: User ID
        file_path: Path to resume file
        
    Returns:
        Dictionary with processing result
    """
    try:
        logger.info(f"Processing resume embeddings for user {user_id}")
        
        # Import here to avoid circular imports
        from app.embeddings.resume_embeddings_service import generate_and_store_resume_embeddings
        from app.resumes.service import extract_resume_text
        
        # Extract text from resume
        resume_text = extract_resume_text(file_path)
        
        # Generate and store embeddings
        success = generate_and_store_resume_embeddings(user_id, resume_text)
        
        if success:
            logger.info(f"✓ Resume embeddings processed for user {user_id}")
            return {"status": "success", "user_id": user_id}
        else:
            logger.error(f"Failed to process resume embeddings for user {user_id}")
            return {"status": "failed", "user_id": user_id, "error": "Embedding generation failed"}
            
    except Exception as e:
        logger.error(f"Error processing resume embeddings: {str(e)}", exc_info=True)
        return {"status": "failed", "user_id": user_id, "error": str(e)}


async def process_job_embeddings_async(job_id: int, recruiter_id: int) -> Dict[str, Any]:
    """
    Process job embeddings asynchronously.
    
    Simplified version - just processes synchronously in background.
    
    Args:
        job_id: Job ID
        recruiter_id: Recruiter ID
        
    Returns:
        Dictionary with processing result
    """
    try:
        logger.info(f"Processing job embeddings for job {job_id}")
        
        # Import here to avoid circular imports
        from app.embeddings.job_embeddings_service import generate_job_embeddings, store_job_embeddings
        from app.jobs.service import get_job
        
        # Get job details
        job = get_job(job_id)
        if not job:
            logger.error(f"Job {job_id} not found")
            return {"status": "failed", "job_id": job_id, "error": "Job not found"}
        
        # Generate embeddings
        embeddings = generate_job_embeddings(job_id)
        
        # Store embeddings
        success = store_job_embeddings(job_id, embeddings, {"recruiter_id": recruiter_id})
        
        if success:
            logger.info(f"✓ Job embeddings processed for job {job_id}")
            return {"status": "success", "job_id": job_id}
        else:
            logger.error(f"Failed to store job embeddings for job {job_id}")
            return {"status": "failed", "job_id": job_id, "error": "Embedding storage failed"}
            
    except Exception as e:
        logger.error(f"Error processing job embeddings: {str(e)}", exc_info=True)
        return {"status": "failed", "job_id": job_id, "error": str(e)}


def get_task_queue() -> list:
    """Get the current task queue."""
    return _task_queue


def clear_task_queue():
    """Clear the task queue."""
    global _task_queue
    _task_queue = []
