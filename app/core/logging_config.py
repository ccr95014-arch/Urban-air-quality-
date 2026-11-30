"""
Structured Application Logging for Nirmala Amritvayu.
Enforces consistent log formats, correlation ID propagation, CWE-117 injection sanitization,
and automated masking of API keys and bearer secrets.
"""

import logging
import re
import sys

SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"AIza[0-9A-Za-z_-]{16,}"),
    re.compile(r"gh[pousr]_[0-9A-Za-z]{20,}"),
    re.compile(r"github_pat_[0-9A-Za-z_]{20,}"),
    re.compile(r"(Bearer\s+)[0-9A-Za-z._-]{10,}", re.IGNORECASE),
)


def sanitize_and_mask_log(text: str) -> str:
    """Sanitizes CR/LF characters (CWE-117) and redacts sensitive credentials."""
    sanitized = text.replace("\r", " ").replace("\n", " ")
    for pattern in SECRET_PATTERNS:
        if "Bearer" in pattern.pattern:
            sanitized = pattern.sub(r"\1***REDACTED***", sanitized)
        else:
            sanitized = pattern.sub("***REDACTED***", sanitized)
    return sanitized


class MaskingFormatter(logging.Formatter):
    """Custom formatter that automatically sanitizes and masks log records."""

    def format(self, record: logging.LogRecord) -> str:
        if not hasattr(record, "request_id"):
            record.request_id = "-"
        rendered = super().format(record)
        return sanitize_and_mask_log(rendered)


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """Configures structured enterprise logger for the application."""
    app_logger = logging.getLogger("nirmala_amritvayu")
    app_logger.setLevel(level)

    # Avoid duplicate handlers on re-initialization
    if not app_logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(level)
        formatter = MaskingFormatter(
            fmt="%(asctime)s [%(levelname)s] [%(name)s] [%(filename)s:%(lineno)d] [req:%(request_id)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        app_logger.addHandler(handler)

    return app_logger


logger = setup_logging()
