"""Error analysis and diagnosis."""
from typing import Dict, Any, Optional
from src.ai.client import get_nvidia_client, NvidiaAPIError
from src.ai.prompts import Prompts, PromptMode
from src.memory.store import get_memory
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ErrorAnalyzer:
    """Analyzes and explains errors."""

    def __init__(self):
        """Initialize error analyzer."""
        self.client = get_nvidia_client()
        self.memory = get_memory()

    def categorize_error(self, error_message: str) -> str:
        """
        Categorize error type based on keywords.

        Args:
            error_message: Error message to categorize

        Returns:
            Error category
        """
        error_lower = error_message.lower()

        categories = {
            "syntax": ["syntax", "invalid syntax", "unexpected token", "indentation"],
            "import": ["modulenotfound", "cannot import", "no module", "import error"],
            "runtime": ["runtimeerror", "valueerror", "typeerror", "attributeerror"],
            "network": ["connection", "timeout", "ssl", "certificate", "refused"],
            "authentication": ["401", "403", "unauthorized", "permission", "denied"],
            "docker": ["docker", "container", "image", "dockerfile"],
            "kubernetes": ["kubectl", "pod", "namespace", "deployment"],
            "database": ["database", "sql", "connection pool", "transaction"],
            "git": ["git", "merge conflict", "push rejected", "branch"],
            "ci_cd": ["github actions", "gitlab ci", "jenkins", "pipeline"],
        }

        for category, keywords in categories.items():
            if any(keyword in error_lower for keyword in keywords):
                return category

        return "general"

    def analyze(self, error_message: str) -> Dict[str, Any]:
        """
        Analyze an error and provide explanation and solution.

        Args:
            error_message: Error message to analyze

        Returns:
            Analysis result with explanation and solution
        """
        logger.info("Analyzing error...")

        # Categorize error
        error_type = self.categorize_error(error_message)
        logger.debug(f"Error categorized as: {error_type}")

        # Format prompt
        user_prompt = Prompts.format_error_analysis(error_message)

        # Get context from memory
        context = self.memory.get_context(limit=3)
        if context != "No previous conversations.":
            user_prompt = Prompts.format_with_context(user_prompt, context)

        try:
            # Call AI
            messages = [
                {
                    "role": "system",
                    "content": Prompts.get_system_prompt(PromptMode.ERROR_ANALYSIS)
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ]

            response = self.client.chat_completion(messages)

            # Store in memory
            self.memory.add_error(
                error_message=error_message,
                error_type=error_type,
                explanation=response,
            )

            # Store conversation
            self.memory.add_conversation(
                user_message=error_message,
                ai_response=response,
                mode="error_analysis",
                metadata={"error_type": error_type},
            )

            logger.info("Error analysis complete")
            return {
                "success": True,
                "error_type": error_type,
                "analysis": response,
            }

        except NvidiaAPIError as e:
            logger.error(f"API error during analysis: {e}")
            return {
                "success": False,
                "error": str(e),
                "error_type": error_type,
            }

        except Exception as e:
            logger.error(f"Unexpected error during analysis: {e}")
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}",
                "error_type": error_type,
            }

    def get_similar_errors(self, error_message: str, limit: int = 3) -> list:
        """
        Find similar errors from memory.

        Args:
            error_message: Error to find similar to
            limit: Maximum number of results

        Returns:
            List of similar errors
        """
        all_errors = self.memory.get_errors()
        error_lower = error_message.lower()

        # Simple similarity: shared keywords
        similar = []
        for stored_error in all_errors:
            stored_msg = stored_error.get("error_message", "").lower()
            # Count matching words
            matching_words = sum(
                1 for word in error_lower.split()
                if word in stored_msg
            )
            if matching_words >= 2:  # At least 2 matching words
                similar.append({
                    "error": stored_error.get("error_message"),
                    "explanation": stored_error.get("explanation"),
                    "solution": stored_error.get("solution"),
                })

        return similar[:limit]
