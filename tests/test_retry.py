"""
Tests for retry decorator with exponential backoff.

Tests retry logic for external service calls.
"""

import pytest
import time
from app.utils.retry import retry, retry_async


class TestRetryDecorator:
    """Tests for retry decorator."""

    def test_retry_success_first_attempt(self):
        """Test successful call on first attempt."""
        call_count = 0

        @retry(max_retries=3, base_delay=0.01)
        def successful_function():
            nonlocal call_count
            call_count += 1
            return "success"

        result = successful_function()

        assert result == "success"
        assert call_count == 1

    def test_retry_success_after_failures(self):
        """Test successful call after some failures."""
        call_count = 0

        @retry(max_retries=3, base_delay=0.01)
        def eventually_successful():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ValueError("Not yet")
            return "success"

        result = eventually_successful()

        assert result == "success"
        assert call_count == 3

    def test_retry_max_retries_exceeded(self):
        """Test failure after max retries exceeded."""
        call_count = 0

        @retry(max_retries=2, base_delay=0.01)
        def always_fails():
            nonlocal call_count
            call_count += 1
            raise ValueError("Always fails")

        with pytest.raises(ValueError):
            always_fails()

        assert call_count == 3  # Initial attempt + 2 retries

    def test_retry_exponential_backoff(self):
        """Test exponential backoff timing."""
        call_times = []

        @retry(max_retries=2, base_delay=0.05, backoff_factor=2)
        def track_timing():
            call_times.append(time.time())
            if len(call_times) < 3:
                raise ValueError("Retry")
            return "success"

        result = track_timing()

        assert result == "success"
        assert len(call_times) == 3

        # Check that delays are approximately correct
        # First delay should be ~0.05s, second delay should be ~0.1s
        delay1 = call_times[1] - call_times[0]
        delay2 = call_times[2] - call_times[1]

        # Allow some tolerance for timing variations
        assert 0.03 < delay1 < 0.15
        assert 0.08 < delay2 < 0.25

    def test_retry_specific_exception(self):
        """Test retry only on specific exceptions."""

        @retry(max_retries=2, base_delay=0.01, exceptions=(ValueError,))
        def raises_type_error():
            raise TypeError("Wrong exception type")

        with pytest.raises(TypeError):
            raises_type_error()

    def test_retry_multiple_exception_types(self):
        """Test retry on multiple exception types."""
        call_count = 0

        @retry(
            max_retries=2,
            base_delay=0.01,
            exceptions=(ValueError, RuntimeError),
        )
        def raises_different_errors():
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise ValueError("First error")
            elif call_count == 2:
                raise RuntimeError("Second error")
            return "success"

        result = raises_different_errors()

        assert result == "success"
        assert call_count == 3

    def test_retry_preserves_function_metadata(self):
        """Test that decorator preserves function metadata."""

        @retry(max_retries=1, base_delay=0.01)
        def documented_function():
            """This is a documented function."""
            return "result"

        assert documented_function.__name__ == "documented_function"
        assert "documented function" in documented_function.__doc__

    def test_retry_with_arguments(self):
        """Test retry with function arguments."""
        call_count = 0

        @retry(max_retries=2, base_delay=0.01)
        def function_with_args(a, b, c=None):
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise ValueError("Retry")
            return a + b + (c or 0)

        result = function_with_args(1, 2, c=3)

        assert result == 6
        assert call_count == 2

    def test_retry_with_keyword_arguments(self):
        """Test retry with keyword arguments."""
        call_count = 0

        @retry(max_retries=1, base_delay=0.01)
        def function_with_kwargs(**kwargs):
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise ValueError("Retry")
            return kwargs.get("value", 0)

        result = function_with_kwargs(value=42)

        assert result == 42
        assert call_count == 2


class TestRetryAsyncDecorator:
    """Tests for async retry decorator."""

    @pytest.mark.asyncio
    async def test_async_retry_success_first_attempt(self):
        """Test successful async call on first attempt."""
        call_count = 0

        @retry_async(max_retries=3, base_delay=0.01)
        async def async_successful():
            nonlocal call_count
            call_count += 1
            return "success"

        result = await async_successful()

        assert result == "success"
        assert call_count == 1

    @pytest.mark.asyncio
    async def test_async_retry_success_after_failures(self):
        """Test successful async call after some failures."""
        call_count = 0

        @retry_async(max_retries=3, base_delay=0.01)
        async def async_eventually_successful():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ValueError("Not yet")
            return "success"

        result = await async_eventually_successful()

        assert result == "success"
        assert call_count == 3

    @pytest.mark.asyncio
    async def test_async_retry_max_retries_exceeded(self):
        """Test async failure after max retries exceeded."""
        call_count = 0

        @retry_async(max_retries=2, base_delay=0.01)
        async def async_always_fails():
            nonlocal call_count
            call_count += 1
            raise ValueError("Always fails")

        with pytest.raises(ValueError):
            await async_always_fails()

        assert call_count == 3  # Initial attempt + 2 retries

    @pytest.mark.asyncio
    async def test_async_retry_with_arguments(self):
        """Test async retry with function arguments."""
        call_count = 0

        @retry_async(max_retries=2, base_delay=0.01)
        async def async_function_with_args(a, b, c=None):
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise ValueError("Retry")
            return a + b + (c or 0)

        result = await async_function_with_args(1, 2, c=3)

        assert result == 6
        assert call_count == 2
