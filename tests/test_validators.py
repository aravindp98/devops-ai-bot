"""Tests for validator utilities."""
import tempfile
from pathlib import Path
import pytest
from src.utils.validators import (
    validate_file_path, validate_directory, validate_api_key, validate_url
)


def test_validate_file_path_exists():
    """Test file path validation with existing file."""
    with tempfile.NamedTemporaryFile() as f:
        result = validate_file_path(f.name, must_exist=True)
        assert isinstance(result, Path)
        assert result.exists()


def test_validate_file_path_not_exists():
    """Test file path validation with non-existent file."""
    with pytest.raises(ValueError, match="does not exist"):
        validate_file_path("/nonexistent/path/file.txt", must_exist=True)


def test_validate_file_path_not_required():
    """Test file path validation without existence requirement."""
    result = validate_file_path("/some/future/path.txt", must_exist=False)
    assert isinstance(result, Path)


def test_validate_directory_exists():
    """Test directory validation with existing directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        result = validate_directory(tmpdir)
        assert isinstance(result, Path)
        assert result.is_dir()


def test_validate_directory_create():
    """Test directory creation during validation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        new_dir = f"{tmpdir}/new_subdir"
        result = validate_directory(new_dir, create=True)
        assert result.exists()
        assert result.is_dir()


def test_validate_directory_not_found():
    """Test directory validation with non-existent directory."""
    with pytest.raises(ValueError, match="does not exist"):
        validate_directory("/nonexistent/directory")


def test_validate_url_http():
    """Test HTTP URL validation."""
    result = validate_url("http://example.com")
    assert result == "http://example.com"


def test_validate_url_https():
    """Test HTTPS URL validation."""
    result = validate_url("https://api.example.com/v1/chat")
    assert result == "https://api.example.com/v1/chat"


def test_validate_url_invalid_protocol():
    """Test URL validation rejects invalid protocols."""
    with pytest.raises(ValueError, match="http:// or https://"):
        validate_url("ftp://example.com")


def test_validate_url_no_protocol():
    """Test URL validation requires protocol."""
    with pytest.raises(ValueError):
        validate_url("example.com")


def test_validate_api_key_valid():
    """Test valid API key."""
    result = validate_api_key("sk-actual-api-key-12345")
    assert result == "sk-actual-api-key-12345"


def test_validate_api_key_too_short():
    """Test API key too short."""
    with pytest.raises(ValueError, match="too short"):
        validate_api_key("short")
