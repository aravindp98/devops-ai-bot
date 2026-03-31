"""Handler for AI responses - formatting and extraction."""
from typing import Optional, List, Dict, Any
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ResponseHandler:
    """Processes and formats AI responses."""

    @staticmethod
    def format_for_display(response: str, width: int = 80) -> str:
        """
        Format response for nice terminal display.

        Args:
            response: Raw AI response
            width: Terminal width for wrapping

        Returns:
            Formatted response
        """
        # Clean up response
        response = response.strip()

        # Add some visual breaks for readability
        lines = response.split('\n')
        formatted_lines = []

        for line in lines:
            # Preserve structure but ensure readability
            if line.strip():
                formatted_lines.append(line)
            else:
                formatted_lines.append("")

        return '\n'.join(formatted_lines)

    @staticmethod
    def extract_steps(response: str) -> List[str]:
        """
        Extract numbered steps from response.

        Args:
            response: AI response containing steps

        Returns:
            List of extracted steps
        """
        import re

        lines = response.split('\n')
        steps = []

        for line in lines:
            # Match numbered steps (1. 2. etc)
            match = re.match(r'^\s*\d+\.\s+(.+)$', line)
            if match:
                steps.append(match.group(1).strip())
            # Also match bullet points
            elif re.match(r'^\s*[-•*]\s+(.+)$', line):
                match = re.match(r'^\s*[-•*]\s+(.+)$', line)
                if match:
                    steps.append(match.group(1).strip())

        return steps

    @staticmethod
    def extract_code_blocks(response: str) -> List[Dict[str, str]]:
        """
        Extract code blocks from response.

        Args:
            response: AI response containing code blocks

        Returns:
            List of dicts with 'language' and 'code' keys
        """
        import re

        code_blocks = []
        # Match ```language code ``` patterns
        pattern = r'```(\w+)?\n(.*?)```'

        for match in re.finditer(pattern, response, re.DOTALL):
            language = match.group(1) or "text"
            code = match.group(2).strip()
            code_blocks.append({
                "language": language,
                "code": code
            })

        return code_blocks

    @staticmethod
    def extract_key_points(response: str) -> List[str]:
        """
        Extract key points or highlights from response.

        Args:
            response: AI response

        Returns:
            List of key points
        """
        import re

        lines = response.split('\n')
        key_points = []

        for line in lines:
            line = line.strip()
            # Look for bold text (both **text** and __text__)
            bold_matches = re.findall(r'\*\*(.+?)\*\*|__(.+?)__', line)
            for match in bold_matches:
                text = match[0] or match[1]
                if text and text not in key_points:
                    key_points.append(text)

        return key_points

    @staticmethod
    def is_error_response(response: str) -> bool:
        """
        Check if response contains error information.

        Args:
            response: AI response

        Returns:
            True if response discusses an error
        """
        error_keywords = [
            "error", "failed", "exception", "crash",
            "problem", "issue", "bug", "invalid",
            "this won't work", "you can't", "not possible"
        ]

        response_lower = response.lower()
        return any(keyword in response_lower for keyword in error_keywords)

    @staticmethod
    def summarize(response: str, max_length: int = 200) -> str:
        """
        Create a brief summary of a response.

        Args:
            response: Full response
            max_length: Maximum summary length

        Returns:
            Brief summary
        """
        # Get first sentence or paragraph
        sentences = response.split('.')
        summary = sentences[0] if sentences else response

        if len(summary) > max_length:
            summary = summary[:max_length].rsplit(' ', 1)[0] + "..."

        return summary.strip()
