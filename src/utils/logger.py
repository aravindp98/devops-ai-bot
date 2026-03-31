"""Centralized logging system for AI DevOps Agent."""
import logging
import logging.handlers
from pathlib import Path
from typing import Optional
from src.config import get_config


class Logger:
    """Centralized logging with console and file handlers."""

    _instance: Optional[logging.Logger] = None

    @classmethod
    def get_logger(cls, name: str = "devops-agent") -> logging.Logger:
        """Get or create logger instance."""
        if cls._instance is None:
            cls._instance = cls._setup_logger(name)
        return cls._instance

    @staticmethod
    def _setup_logger(name: str) -> logging.Logger:
        """Setup logger with console and file handlers."""
        config = get_config()
        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, config.log_level))

        # Create logs directory
        log_path = Path(config.log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        # Console handler
        import sys, io
        stream = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
        console_handler = logging.StreamHandler(stream)
        console_handler.setLevel(getattr(logging, config.log_level))
        console_format = logging.Formatter(
            f"[%(levelname)s] %(message)s"
        )
        console_handler.setFormatter(console_format)
        logger.addHandler(console_handler)

        # File handler with rotation
        file_handler = logging.handlers.RotatingFileHandler(
            config.log_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding='utf-8',
            errors='replace'
        )
        file_handler.setLevel(logging.DEBUG)
        file_format = logging.Formatter(
            "%(asctime)s [%(name)s] [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler.setFormatter(file_format)
        logger.addHandler(file_handler)

        return logger


# Convenience function
def get_logger(name: str = "devops-agent") -> logging.Logger:
    """Get logger instance."""
    return Logger.get_logger(name)
