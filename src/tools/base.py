"""Base tool interface for AI DevOps Agent."""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from src.utils.logger import get_logger

logger = get_logger(__name__)


class Tool(ABC):
    """Abstract base class for all tools."""

    def __init__(self, name: str, description: str):
        """
        Initialize tool.

        Args:
            name: Tool name
            description: Tool description
        """
        self.name = name
        self.description = description

    @abstractmethod
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute the tool.

        Args:
            **kwargs: Tool-specific arguments

        Returns:
            Result dict with 'success', 'data', and optional 'error'
        """
        pass

    def _success(self, data: Any, **extra) -> Dict[str, Any]:
        """Create a success result."""
        return {
            "success": True,
            "data": data,
            **extra
        }

    def _error(self, error: str, **extra) -> Dict[str, Any]:
        """Create an error result."""
        logger.error(f"Tool {self.name} error: {error}")
        return {
            "success": False,
            "error": error,
            **extra
        }

    def __str__(self) -> str:
        """String representation."""
        return f"{self.name}: {self.description}"
