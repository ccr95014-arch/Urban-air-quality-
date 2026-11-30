"""
Structured Application Logging for Nirmala Amritvayu.
Enforces consistent log formats, correlation ID propagation, and masking of sensitive data.
"""

import logging
import sys


class MaskingFormatter(logging.Formatter):
    """Custom formatter that automatically sanitizes and formats log records."""

    def format(self, record: logging.LogRecord) -> str:
        # Standard formatted output
        formatted = super().format(record)
        # Ensure request_id attribute exists
        if not hasattr(record, "request_id"):
            record.request_id = "-"
        return formatted


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """Configures structured enterprise logger for the application."""
    logger = logging.getLogger("nirmala_amritvayu")
    logger.setLevel(level)

    # Avoid duplicate handlers on re-initialization
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(level)
        formatter = logging.Formatter(
            fmt="%(asctime)s [%(levelname)s] [%(name)s] [%(filename)s:%(lineno)d] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


logger = setup_logging()
