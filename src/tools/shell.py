"""Shell command execution tool."""
import subprocess
from typing import Any, Dict, Optional
from src.tools.base import Tool
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ShellTool(Tool):
    """Execute shell commands safely."""

    def __init__(self, enable_dangerous: bool = False):
        """
        Initialize shell tool.

        Args:
            enable_dangerous: Allow dangerous commands (USE CAREFULLY)
        """
        super().__init__("shell", "Execute shell commands")
        self.enable_dangerous = enable_dangerous
        self.dangerous_patterns = [
            "rm -rf",
            "sudo",
            ":(){:|:&};:",  # Virus
            "dd ",
            "mkfs",
            "shutdown",
            "reboot",
        ]

    def is_safe(self, command: str) -> bool:
        """Check if command is safe to execute."""
        command_lower = command.lower()
        for pattern in self.dangerous_patterns:
            if pattern.lower() in command_lower:
                if not self.enable_dangerous:
                    return False
        return True

    def execute(
        self,
        command: str,
        cwd: Optional[str] = None,
        timeout: int = 30,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute a shell command.

        Args:
            command: Command to execute
            cwd: Working directory
            timeout: Timeout in seconds
            **kwargs: Additional arguments

        Returns:
            Result with stdout, stderr, return_code
        """
        try:
            # Safety check
            if not self.is_safe(command):
                return self._error(
                    f"Dangerous command blocked: {command}. "
                    "Enable with caution if needed."
                )

            logger.debug(f"Executing command: {command}")

            result = subprocess.run(
                command,
                shell=True,
                cwd=cwd,
                capture_output=True,
                timeout=timeout,
                text=True,
            )

            return self._success(
                {
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "return_code": result.returncode,
                },
                command=command,
            )

        except subprocess.TimeoutExpired:
            return self._error(f"Command timeout after {timeout}s")

        except Exception as e:
            return self._error(f"Failed to execute command: {str(e)}")
