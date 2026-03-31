"""GitHub repository reading tool."""
import subprocess
import os
from pathlib import Path
from typing import Any, Dict, Optional
from src.tools.base import Tool
from src.utils.logger import get_logger

logger = get_logger(__name__)


class GitHubReaderTool(Tool):
    """Read and analyze GitHub repositories."""

    def __init__(self):
        """Initialize GitHub reader tool."""
        super().__init__("github_reader", "Clone and analyze GitHub repos")
        self.cache_dir = Path("cache/repos")
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def clone_repo(
        self,
        repo_url: str,
        local_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Clone a GitHub repository.

        Args:
            repo_url: GitHub repository URL
            local_path: Where to clone (uses cache if not provided)

        Returns:
            Result with clone path
        """
        try:
            if not repo_url.endswith(".git"):
                repo_url = repo_url.rstrip("/") + ".git"

            # Generate local path
            if local_path is None:
                repo_name = repo_url.split("/")[-1].replace(".git", "")
                local_path = str(self.cache_dir / repo_name)

            local_path = Path(local_path)

            # Check if already cloned
            if local_path.exists():
                logger.info(f"Repository already cached at {local_path}")
                return self._success({
                    "path": str(local_path),
                    "cached": True,
                })

            logger.info(f"Cloning {repo_url} to {local_path}")
            local_path.parent.mkdir(parents=True, exist_ok=True)

            result = subprocess.run(
                ["git", "clone", repo_url, str(local_path)],
                capture_output=True,
                timeout=60,
                text=True,
            )

            if result.returncode != 0:
                return self._error(f"Clone failed: {result.stderr}")

            return self._success({
                "path": str(local_path),
                "cached": False,
                "url": repo_url,
            })

        except subprocess.TimeoutExpired:
            return self._error("Clone operation timed out")
        except Exception as e:
            return self._error(f"Failed to clone repo: {str(e)}")

    def get_readme(self, repo_path: str) -> Dict[str, Any]:
        """
        Get README content from a repository.

        Args:
            repo_path: Repository directory path

        Returns:
            Result with README content
        """
        try:
            repo_dir = Path(repo_path)
            if not repo_dir.exists():
                return self._error(f"Repository not found: {repo_path}")

            # Look for README variants
            readme_names = ["README.md", "README.txt", "README", "readme.md"]
            for name in readme_names:
                readme_path = repo_dir / name
                if readme_path.exists():
                    with open(readme_path, "r", encoding="utf-8") as f:
                        content = f.read()
                    return self._success({
                        "path": str(readme_path),
                        "name": name,
                        "content": content,
                    })

            return self._error("No README file found in repository")

        except Exception as e:
            return self._error(f"Failed to read README: {str(e)}")

    def get_repo_info(self, repo_path: str) -> Dict[str, Any]:
        """
        Get basic information about a repository.

        Args:
            repo_path: Repository directory path

        Returns:
            Result with repo info
        """
        try:
            repo_dir = Path(repo_path)
            result = {
                "path": str(repo_dir),
                "name": repo_dir.name,
            }

            # Get git remote URL
            try:
                git_remote = subprocess.run(
                    ["git", "-C", str(repo_dir), "config", "--get", "remote.origin.url"],
                    capture_output=True,
                    timeout=10,
                    text=True,
                )
                if git_remote.returncode == 0:
                    result["remote_url"] = git_remote.stdout.strip()
            except:
                pass

            # Count programming languages by file extension
            extensions = {}
            for file in repo_dir.rglob("*"):
                if file.is_file() and not file.name.startswith("."):
                    ext = file.suffix or "no_extension"
                    extensions[ext] = extensions.get(ext, 0) + 1

            result["file_types"] = extensions

            return self._success(result)

        except Exception as e:
            return self._error(f"Failed to get repo info: {str(e)}")

    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute GitHub operations.

        Args:
            action: 'clone', 'info', or 'readme'
            repo_url: Repository URL (for clone)
            repo_path: Repository path (for info/readme)
            **kwargs: Action-specific arguments

        Returns:
            Result of operation
        """
        action = kwargs.get("action", "clone")

        try:
            if action == "clone":
                repo_url = kwargs.get("repo_url")
                if not repo_url:
                    return self._error("'repo_url' argument required for clone action")
                return self.clone_repo(repo_url, kwargs.get("local_path"))

            elif action == "info":
                repo_path = kwargs.get("repo_path")
                if not repo_path:
                    return self._error("'repo_path' argument required for info action")
                return self.get_repo_info(repo_path)

            elif action == "readme":
                repo_path = kwargs.get("repo_path")
                if not repo_path:
                    return self._error("'repo_path' argument required for readme action")
                return self.get_readme(repo_path)

            else:
                return self._error(f"Unknown action: {action}")

        except Exception as e:
            return self._error(f"Operation failed: {str(e)}")
