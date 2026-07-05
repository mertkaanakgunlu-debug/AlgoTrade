import logging
import os

import structlog

from algotrade.config.settings import AppSettings
from algotrade.logging.redaction import SecretRedactor


def setup_logging(settings: AppSettings) -> None:
    """Set up structured logging using structlog with secret redaction."""
    # Ensure log directory exists if we logging to a file in the future
    if settings.logging.log_dir:
        os.makedirs(settings.logging.log_dir, exist_ok=True)

    # Base logging level mapping
    log_level = getattr(logging, settings.logging.level.upper(), logging.INFO)

    # Initialize redactor processor
    sensitive_values = []
    if settings.api_key:
        sensitive_values.append(settings.api_key)
    if settings.api_secret:
        sensitive_values.append(settings.api_secret)

    redactor = SecretRedactor(
        sensitive_values=sensitive_values if settings.logging.redact_secrets else None,
    )

    shared_processors = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        redactor,
    ]

    if settings.logging.format == "json":
        renderer = structlog.processors.JSONRenderer()
    else:
        renderer = structlog.dev.ConsoleRenderer()

    # Configure stdlib logging bridge if needed, or configure structlog directly
    structlog.configure(
        processors=[
            *shared_processors,
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            renderer,
        ],
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )
