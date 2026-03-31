"""Tests for file reader tool."""
import pytest
from src.tools.file_reader import FileReaderTool


@pytest.fixture
def file_reader():
    """Create file reader instance."""
    return FileReaderTool()


def test_read_file(file_reader, temp_project):
    """Test reading a file."""
    readme_path = str(temp_project / "README.md")
    result = file_reader.read_file(readme_path)

    assert result["success"] is True
    assert "# Test Project" in result["data"]["content"]
    assert result["data"]["line_count"] == 1


def test_read_file_not_found(file_reader):
    """Test reading non-existent file."""
    result = file_reader.read_file("/nonexistent/file.txt")
    assert result["success"] is False
    assert "does not exist" in result["error"]


def test_read_file_with_line_limit(file_reader, temp_project):
    """Test reading file with line limit."""
    # Create multi-line file
    multi_file = temp_project / "multi.txt"
    multi_file.write_text("Line 1\nLine 2\nLine 3\nLine 4")

    result = file_reader.read_file(str(multi_file), lines=2)
    assert result["success"] is True
    assert result["data"]["line_count"] == 2


def test_directory_tree(file_reader, temp_project):
    """Test directory tree generation."""
    result = file_reader.execute(action="tree", path=str(temp_project))

    assert result["success"] is True
    tree = result["data"]["tree"]

    # Should contain directory names
    assert "src" in tree or "tests" in tree
    assert "README.md" in tree or "requirements.txt" in tree


def test_list_directory(file_reader, temp_project):
    """Test listing directory contents."""
    result = file_reader.execute(action="list", path=str(temp_project))

    assert result["success"] is True
    files = result["data"]["files"]
    dirs = result["data"]["directories"]

    # Should have found files and directories
    assert len(files) > 0 or len(dirs) > 0

    # Should find README.md
    file_names = [f["name"] for f in files]
    assert "README.md" in file_names or "requirements.txt" in file_names


def test_list_directory_with_filter(file_reader, temp_project):
    """Test listing with file extension filter."""
    result = file_reader.execute(
        action="list",
        path=str(temp_project),
        extensions=[".py"]
    )

    assert result["success"] is True
    files = result["data"]["files"]

    # Should only have Python files
    for f in files:
        assert f["name"].endswith(".py")


def test_is_ignored(file_reader):
    """Test that ignored patterns are detected."""
    from pathlib import Path

    # Should ignore
    assert file_reader._is_ignored(Path("__pycache__")) is True
    assert file_reader._is_ignored(Path(".git")) is True
    assert file_reader._is_ignored(Path(".env")) is True

    # Should not ignore
    assert file_reader._is_ignored(Path("main.py")) is False
    assert file_reader._is_ignored(Path("README.md")) is False


def test_execute_unknown_action(file_reader, temp_project):
    """Test execute with unknown action."""
    result = file_reader.execute(
        action="unknown",
        path=str(temp_project)
    )

    assert result["success"] is False
    assert "Unknown action" in result["error"]
