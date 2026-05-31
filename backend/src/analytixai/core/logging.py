"""Structured logging configuration for AnalytixAI."""

import structlog
import logging
from analytixai.core.config import settings

def setup_logging():
    """Configure structured logging."""
    
    # Map string level to int
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer()
        ],
        logger_factory=structlog.PrintLoggerFactory(),
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        cache_logger_on_first_use=True,
    )

    return structlog.get_logger("analytixai")


# Global logger
logger = setup_logging()
