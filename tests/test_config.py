"""Tests for configuration system."""
import os
import tempfile
from pathlib import Path
import pytest
from src.config import Config, load_config
from src.utils.validators import (
    validate_api_key, validate_url, validate_model_name
)


def test_config_initialization():
    """Test creating a Config object."""
    config = Config(nvidia_api_key="test-key-1234567890")
    assert config.nvidia_api_key == "test-key-1234567890"
    assert config.log_level == "INFO"
    assert config.max_tokens == 2000


def test_config_missing_api_key():
    """Test that Config requires API key."""
    with pytest.raises(ValueError, match="API key"):
        Config(nvidia_api_key="")


def test_validate_api_key():
    """Test API key validation."""
    # Valid key
    result = validate_api_key("actual-api-key-here")
    assert result == "actual-api-key-here"

    # Invalid keys
    with pytest.raises(ValueError):
        validate_api_key("")

    with pytest.raises(ValueError):
        validate_api_key("short")


def test_validate_url():
    """Test URL validation."""
    # Valid URLs
    assert validate_url("https://api.example.com")
    assert validate_url("http://localhost:8000")

    # Invalid URLs
    with pytest.raises(ValueError):
        validate_url("not-a-url")

    with pytest.raises(ValueError):
        validate_url("ftp://example.com")  # Only http/https


def test_validate_model_name():
    """Test model name validation."""
    # Valid
    result = validate_model_name("meta/llama-3.1-70b-instruct")
    assert result == "meta/llama-3.1-70b-instruct"

    # Invalid (no provider)
    with pytest.raises(ValueError, match="provider/model"):
        validate_model_name("llama-3.1-70b")


def test_load_config_with_env_vars(monkeypatch):
    """Test loading config from environment variables."""
    monkeypatch.setenv("NVIDIA_API_KEY", "env-api-key")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("MAX_TOKENS", "4000")

    config = load_config()
    assert config.nvidia_api_key == "env-api-key"
    assert config.log_level == "DEBUG"
    assert config.max_tokens == 4000


def test_load_config_with_yaml(tmp_path, monkeypatch):
    """Test loading config from YAML file."""
    # Create temp YAML config
    config_file = tmp_path / "test_config.yaml"
    config_file.write_text("""
nvidia_api_key: yaml-api-key
log_level: WARNING
max_tokens: 3000
team_name: Test Team
""")

    config = load_config(str(config_file))
    assert config.nvidia_api_key == "yaml-api-key"  # YAML should provide this
    assert config.log_level == "WARNING"
    assert config.max_tokens == 3000


def test_config_creates_directories():
    """Test that Config creates necessary directories."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Change log file to temp dir
        config = Config(
            nvidia_api_key="test-key-1234567890",
            log_file=f"{tmpdir}/logs/test.log",
            memory_dir=f"{tmpdir}/memory"
        )

        # Directories should be created
        assert Path(config.memory_dir).exists()
        assert Path(config.log_file).parent.exists()
