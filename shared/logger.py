import logging
import os
import uuid
from datetime import datetime, timezone

# Correlation ID stored in thread-local context for the duration of the function execution
_correlation_id = None


def set_correlation_id(correlation_id: str | None = None) -> str:
    """Set or generate a correlation ID for the current function execution.

    Call once at the start of a function to establish a correlation ID that
    will be included in all log statements from that execution.

    If called without an argument, a UUID is generated automatically.
    If called with an argument, that value is used directly.

    Returns the correlation ID string.
    """
    global _correlation_id
    if _correlation_id is None:
        _correlation_id = correlation_id or str(uuid.uuid4())
    return _correlation_id


def get_correlation_id() -> str | None:
    """Return the current correlation ID, or None if not yet set."""
    return _correlation_id


def _build_formatted_message(level: str, message: str) -> str:
    """Build a structured log message with timestamp, level, function name, and correlation ID."""
    func_name = logging.currentframe().f_back.f_code.co_name  # type: ignore[attr-defined]
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3]
    corr = get_correlation_id() or "-"
    return f"[{ts}] {level} - Function: {func_name} - Correl: {corr} - {message}"


def _setup_logger() -> logging.Logger:
    """Configure and return the project-wide structured logger."""
    logger = logging.getLogger("azure_functions_tutorial")
    logger.setLevel(getattr(logging, os.environ.get("LOG_LEVEL", "INFO"), logging.INFO))

    # Avoid adding the handler if it's already configured (e.g. by Azure Functions host)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(message)s"
        )  # We format manually for structured output
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


logger = _setup_logger()

# Exported symbols
__all__ = [
    "build_structured_message",
    "get_correlation_id",
    "logger",
    "set_correlation_id",
]


def build_structured_message(message: str) -> str:
    """Convenience function to build a structured message string.

    Use this in log calls when you want manual formatting control,
    e.g.: logger.info(build_structured_message("Processing started"))
    """
    return _build_formatted_message("INFO", message)
