"""Logging configuration for DonBroke.

This module provides centralized logging configuration for the entire
DonBroke package, ensuring consistent logging behavior across all modules.
"""

import sys
from typing import Optional
from pathlib import Path
from loguru import logger


class LoggingConfig:
    """Centralized logging configuration for DonBroke using loguru."""
    
    DEFAULT_FORMAT = "{time:HH:mm:ss} | <level>{level}</level> | <bold>{message}</bold>"
    
    @classmethod
    def setup_logging(
        cls, 
        level: str = "INFO",
        format_string: Optional[str] = None,
        log_file: Optional[Path] = None,
        console_output: bool = True
    ) -> None:
        """Setup logging configuration for the entire package.
        
        Args:
            level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            format_string: Custom format string for log messages  
            log_file: Optional file path for log output
            console_output: Whether to output logs to console
        """
        # Remove default handler
        logger.remove()
        
        # Configure custom color for INFO level
        logger.level("INFO", color="<green>")
        
        # Get format string
        log_format = format_string or cls.DEFAULT_FORMAT
        
        # Add console handler if requested
        if console_output:
            logger.add(
                sys.stdout,
                format=log_format,
                level=level.upper(),
                colorize=True
            )
        
        # Add file handler if requested
        if log_file:
            logger.add(
                log_file,
                format=log_format,
                level=level.upper(),
                rotation="10 MB",
                retention="1 week",
                compression="zip"
            )
    
    @classmethod
    def configure_debug_level(cls, debug: bool) -> None:
        """Configure logging level based on debug flag."""
        if debug:
            cls.setup_logging(level="DEBUG")
        else:
            cls.setup_logging(level="INFO")
    
    @classmethod
    def get_logger(cls, name: str):
        """Get a logger instance for a specific module.
        
        Args:
            name: Module name (typically __name__)
            
        Returns:
            Configured logger instance with context
        """
        # Create a contextualized logger that includes module name
        return logger.bind(name=f"don_broke.{name}")


# Default setup when module is imported
LoggingConfig.setup_logging()