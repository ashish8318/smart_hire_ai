"""
Retry logic with exponential backoff for external service calls.

Provides a decorator for automatic retry with exponential backoff strategy.
"""

import time
import functools
from typing import Callable, Any, TypeVar, Optional
from app.utils.logger import get_logger

logger = get_logger(__name__)

T = TypeVar("T")

# Default retry configuration
DEFAULT_MAX_RETRIES = 3
DEFAULT_BASE_DELAY = 60  # seconds
DEFAULT_BACKOFF_FACTOR = 2


def retry(
    max_retries: int = DEFAULT_MAX_RETRIES,
    base_delay: int = DEFAULT_BASE_DELAY,
    backoff_factor: float = DEFAULT_BACKOFF_FACTOR,
    exceptions: tuple = (Exception,),
) -> Callable:
    """
    Decorator for retrying function calls with exponential backoff.

    Retries a function call up to max_retries times with exponential backoff.
    Delay between retries: base_delay * (backoff_factor ^ attempt_number)

    Args:
        max_retries: Maximum number of retry attempts (default: 3)
        base_delay: Base delay in seconds between retries (default: 60)
        backoff_factor: Multiplier for exponential backoff (default: 2)
        exceptions: Tuple of exceptions to catch and retry on (default: all exceptions)

    Returns:
        Decorated function that retries on failure

    Example:
        @retry(max_retries=3, base_delay=60, backoff_factor=2)
        def call_external_service():
            # Call external service
            pass
    """

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        """Decorator function."""

        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            """Wrapper function with retry logic."""
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    logger.debug(
                        f"Calling {func.__name__} (attempt {attempt + 1}/{max_retries + 1})"
                    )

                    result = func(*args, **kwargs)

                    if attempt > 0:
                        logger.info(
                            f"{func.__name__} succeeded after {attempt} retries"
                        )

                    return result

                except exceptions as e:
                    last_exception = e

                    if attempt < max_retries:
                        # Calculate delay with exponential backoff
                        delay = base_delay * (backoff_factor ** attempt)

                        logger.warning(
                            f"{func.__name__} failed (attempt {attempt + 1}/{max_retries + 1}): {str(e)}. "
                            f"Retrying in {delay} seconds..."
                        )

                        time.sleep(delay)
                    else:
                        logger.error(
                            f"{func.__name__} failed after {max_retries + 1} attempts: {str(e)}"
                        )

            # If we get here, all retries failed
            raise last_exception

        return wrapper

    return decorator


def retry_async(
    max_retries: int = DEFAULT_MAX_RETRIES,
    base_delay: int = DEFAULT_BASE_DELAY,
    backoff_factor: float = DEFAULT_BACKOFF_FACTOR,
    exceptions: tuple = (Exception,),
) -> Callable:
    """
    Decorator for retrying async function calls with exponential backoff.

    Retries an async function call up to max_retries times with exponential backoff.
    Delay between retries: base_delay * (backoff_factor ^ attempt_number)

    Args:
        max_retries: Maximum number of retry attempts (default: 3)
        base_delay: Base delay in seconds between retries (default: 60)
        backoff_factor: Multiplier for exponential backoff (default: 2)
        exceptions: Tuple of exceptions to catch and retry on (default: all exceptions)

    Returns:
        Decorated async function that retries on failure
    """

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        """Decorator function."""

        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> T:
            """Wrapper function with retry logic."""
            import asyncio

            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    logger.debug(
                        f"Calling {func.__name__} (attempt {attempt + 1}/{max_retries + 1})"
                    )

                    result = await func(*args, **kwargs)

                    if attempt > 0:
                        logger.info(
                            f"{func.__name__} succeeded after {attempt} retries"
                        )

                    return result

                except exceptions as e:
                    last_exception = e

                    if attempt < max_retries:
                        # Calculate delay with exponential backoff
                        delay = base_delay * (backoff_factor ** attempt)

                        logger.warning(
                            f"{func.__name__} failed (attempt {attempt + 1}/{max_retries + 1}): {str(e)}. "
                            f"Retrying in {delay} seconds..."
                        )

                        await asyncio.sleep(delay)
                    else:
                        logger.error(
                            f"{func.__name__} failed after {max_retries + 1} attempts: {str(e)}"
                        )

            # If we get here, all retries failed
            raise last_exception

        return wrapper

    return decorator
