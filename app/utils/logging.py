"""
Logging utilities for the AI Agent application.

Provides structured JSON logging for better observability
and debugging across all application components.
"""

import logging
import sys
import json
from datetime import datetime
from typing import Any, Dict, Optional
from app.config import get_settings


class JSONFormatter(logging.Formatter):
    """
    Custom formatter that outputs logs as JSON structures.
    
    This enables better log aggregation and analysis in production
    environments while remaining human-readable during development.
    """
    
    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as JSON.
        
        Args:
            record: The log record to format
            
        Returns:
            JSON-formatted log string
        """
        log_data: Dict[str, Any] = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add any extra fields from the record
        if hasattr(record, "extra_fields"):
            log_data.update(record.extra_fields)
        
        return json.dumps(log_data)


def setup_logging(name: Optional[str] = None) -> logging.Logger:
    """
    Set up and configure a logger with JSON formatting.
    
    Args:
        name: Optional logger name (defaults to root logger)
        
    Returns:
        Configured logger instance
    """
    settings = get_settings()
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, settings.log_level.upper()))
    
    # Avoid duplicate handlers if logger already configured
    if logger.handlers:
        return logger
    
    # Create console handler with JSON formatter
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    logger.addHandler(handler)
    
    return logger


def log_with_context(
    logger: logging.Logger,
    level: str,
    message: str,
    **context: Any
) -> None:
    """
    Log a message with additional context fields.
    
    Args:
        logger: The logger instance to use
        level: Log level (debug, info, warning, error, critical)
        message: The log message
        **context: Additional context fields to include in the log
    """
    # Create a log record with extra fields
    log_method = getattr(logger, level.lower())
    
    # Store context in a way the JSONFormatter can access it
    extra_record = {"extra_fields": context}
    log_method(message, extra=extra_record)
