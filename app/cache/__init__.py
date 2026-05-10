"""Cache management module for Smart Hire AI."""

from app.cache.cache_manager import (
    store_cached_jobs,
    get_cached_jobs,
    mark_cache_stale,
    clear_all_caches,
)

__all__ = [
    "store_cached_jobs",
    "get_cached_jobs",
    "mark_cache_stale",
    "clear_all_caches",
]
