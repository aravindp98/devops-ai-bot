"""File and directory reading tool."""
from pathlib import Path
from typing import Any, Dict, Optional, List
from src.tools.base import Tool
from src.utils.logger import get_logger
from src.utils.validators import validate_file_path, validate_directory

logger = get_logger(__name__)


class FileReaderTool(Tool):
    """Read project files and directory structures."""

    def __init__(self):
        """Initialize file reader tool."""
        super().__init__("file_reader", "Read project files and structures")

    def _is_ignored(self, path: Path) -> bool:
        """Check if path should be ignored."""
        ignored_dirs = {
            "__pycache__", ".git", "node_modules", ".venv", "venv",
            ".env", "dist", "build", ".pytest_cache", ".coverage"
        }
        ignored_extensions = {
            ".pyc", ".o", ".so", ".class", ".jar", ".egg-info"
        }

        name = path.name
        if name in ignored_dirs or path.suffix in ignored_extensions:
            return True
        if name.startswith("."):
            return True

        return False

    def get_directory_tree(
        self,
        path: str,
        max_depth: int = 3,
        current_depth: int = 0,
        prefix: str = "",
    ) -> str:
        """
        Generate a text tree of directory structure.

        Args:
            path: Directory path
            max_depth: Maximum depth to traverse
            current_depth: Current recursion depth
            prefix: Prefix for formatting

        Returns:
            Text tree representation
        """
        try:
            path = validate_directory(path)

            if current_depth >= max_depth:
                return ""

            tree_lines = []
            try:
                items = sorted(path.iterdir())
            except PermissionError:
                return f"{prefix}[Permission Denied]\n"

            # Filter ignored items
            items = [item for item in items if not self._is_ignored(item)]

            for i, item in enumerate(items):
                is_last = i == len(items) - 1
                current_prefix = "└── " if is_last else "├── "
                tree_lines.append(f"{prefix}{current_prefix}{item.name}")

                if item.is_dir():
                    next_prefix = prefix + ("    " if is_last else "│   ")
                    subtree = self.get_directory_tree(
                        str(item),
                        max_depth=max_depth,
                        current_depth=current_depth + 1,
                        prefix=next_prefix,
                    )
                    if subtree:
                        tree_lines.append(subtree.rstrip())

            return "\n".join(tree_lines)

        except ValueError as e:
            return f"Error: {str(e)}"

    def read_file(
        self,
        path: str,
        lines: Optional[int] = None,
        start_line: int = 1,
    ) -> Dict[str, Any]:
        """
        Read a file with optional line limiting.

        Args:
            path: File path
            lines: Number of lines to read (None for all)
            start_line: Starting line number

        Returns:
            Result with file content
        """
        try:
            file_path = validate_file_path(path, must_exist=True)

            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Apply line limits
            content_lines = content.split("\n")
            if lines:
                end_line = start_line + lines
                content_lines = content_lines[start_line - 1:end_line]

            content = "\n".join(content_lines)

            return self._success({
                "path": str(file_path),
                "content": content,
                "line_count": len(content_lines),
            })

        except ValueError as e:
            return self._error(str(e))
        except Exception as e:
            return self._error(f"Failed to read file: {str(e)}")

    def list_directory(
        self,
        path: str,
        extensions: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        List files in a directory.

        Args:
            path: Directory path
            extensions: Filter by file extensions (e.g., ['.py', '.js'])

        Returns:
            Result with file list
        """
        try:
            dir_path = validate_directory(path)

            files = []
            dirs = []

            for item in sorted(dir_path.iterdir()):
                if self._is_ignored(item):
                    continue

                if item.is_file():
                    if extensions is None or item.suffix in extensions:
                        files.append({
                            "name": item.name,
                            "path": str(item),
                            "size": item.stat().st_size,
                        })
                elif item.is_dir():
                    dirs.append({
                        "name": item.name,
                        "path": str(item),
                    })

            return self._success({
                "path": str(dir_path),
                "files": files,
                "directories": dirs,
            })

        except ValueError as e:
            return self._error(str(e))
        except Exception as e:
            return self._error(f"Failed to list directory: {str(e)}")

    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute file reading operations.

        Args:
            action: 'read', 'tree', or 'list'
            path: File/directory path
            **kwargs: Action-specific arguments

        Returns:
            Result of operation
        """
        action = kwargs.get("action", "read")
        path = kwargs.get("path")

        if not path:
            return self._error("'path' argument is required")

        try:
            if action == "read":
                return self.read_file(
                    path,
                    lines=kwargs.get("lines"),
                    start_line=kwargs.get("start_line", 1),
                )
            elif action == "tree":
                tree = self.get_directory_tree(
                    path,
                    max_depth=kwargs.get("max_depth", 3),
                )
                return self._success({"tree": tree, "path": path})

            elif action == "list":
                return self.list_directory(
                    path,
                    extensions=kwargs.get("extensions"),
                )

            else:
                return self._error(f"Unknown action: {action}")

        except Exception as e:
            return self._error(f"Operation failed: {str(e)}")
