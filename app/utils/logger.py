"""
Logging configuration module for Smart Hire AI.

Sets up structured logging with appropriate log levels and formats.
Provides logger instances for different modules.
"""

import logging
import logging.config
import json
from datetime import datetime
from typing import Optional
from app.config import settings


class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging."""

    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        # Add extra fields if present
        if hasattr(record, "extra_fields"):
            log_data.update(record.extra_fields)

        return json.dumps(log_data)


class PlainFormatter(logging.Formatter):
    """Custom plain text formatter for readable logging."""

    def format(self, record: logging.LogRecord) -> str:
        """Format log record as plain text."""
        timestamp = datetime.utcnow().isoformat()
        message = f"[{timestamp}] [{record.levelname}] {record.name}: {record.getMessage()}"

        if record.exc_info:
            message += f"\n{self.formatException(record.exc_info)}"

        return message


def setup_logging() -> None:
    """
    Configure logging for the application.

    Sets up logging based on LOG_FORMAT environment variable:
    - "json": Structured JSON logging
    - "plain": Plain text logging (default)
    """
    log_level = getattr(logging, settings.log_level)

    # Choose formatter based on configuration
    if settings.log_format.lower() == "json":
        formatter = JSONFormatter()
    else:
        formatter = PlainFormatter()

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    # File handler (optional - logs to app.log)
    try:
        file_handler = logging.FileHandler("app.log")
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    except Exception as e:
        root_logger.warning(f"Could not set up file logging: {str(e)}")

    # Set specific loggers
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("chromadb").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for a specific module.

    Args:
        name: Logger name (typically __name__)

    Returns:
        Configured logger instance
    """
    return logging.getLogger(name)


# Initialize logging on module import
setup_logging()


def log_with_context(
    logger: logging.Logger,
    level: str,
    message: str,
    **context_fields
) -> None:
    """
    Log a message with additional context fields.

    Args:
        logger: Logger instance
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        message: Log message
        **context_fields: Additional context fields to include in log
    """
    log_level = getattr(logging, level.upper())
    record = logger.makeRecord(
        logger.name,
        log_level,
        "(unknown file)",
        0,
        message,
        (),
        None,
    )
    record.extra_fields = context_fields
    logger.handle(record)
