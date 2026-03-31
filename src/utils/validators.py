"""Input validation utilities."""
import os
from pathlib import Path
from typing import Optional


def validate_file_path(path: str, must_exist: bool = True) -> Path:
    """
    Validate and convert file path string to Path object.

    Args:
        path: File path string
        must_exist: If True, path must exist

    Returns:
        Path object

    Raises:
        ValueError: If validation fails
    """
    try:
        p = Path(path).resolve()
        if must_exist and not p.exists():
            raise ValueError(f"Path does not exist: {path}")
        return p
    except Exception as e:
        raise ValueError(f"Invalid file path '{path}': {str(e)}")


def validate_directory(path: str, create: bool = False) -> Path:
    """
    Validate and convert directory path string to Path object.

    Args:
        path: Directory path string
        create: If True, create the directory if it doesn't exist

    Returns:
        Path object

    Raises:
        ValueError: If validation fails
    """
    try:
        p = Path(path).resolve()
        if not p.exists():
            if create:
                p.mkdir(parents=True, exist_ok=True)
            else:
                raise ValueError(f"Directory does not exist: {path}")
        if not p.is_dir():
            raise ValueError(f"Path is not a directory: {path}")
        return p
    except Exception as e:
        raise ValueError(f"Invalid directory path '{path}': {str(e)}")


def validate_api_key(key: str) -> str:
    """
    Validate API key format.

    Args:
        key: API key string

    Returns:
        Validated key

    Raises:
        ValueError: If key is invalid
    """
    if not key or not isinstance(key, str):
        raise ValueError("API key must be a non-empty string")
    if len(key) < 10:
        raise ValueError("API key appears to be invalid (too short)")
    return key.strip()


def validate_model_name(name: str) -> str:
    """
    Validate LLM model name format.

    Args:
        name: Model name (e.g., 'meta/llama-3.1-70b-instruct')

    Returns:
        Validated name

    Raises:
        ValueError: If name is invalid
    """
    if not name or not isinstance(name, str):
        raise ValueError("Model name must be a non-empty string")
    if "/" not in name:
        raise ValueError("Model name should be in format 'provider/model'")
    return name.strip()


def validate_url(url: str) -> str:
    """
    Basic URL validation.

    Args:
        url: URL string

    Returns:
        Validated URL

    Raises:
        ValueError: If URL is invalid
    """
    if not url or not isinstance(url, str):
        raise ValueError("URL must be a non-empty string")
    if not url.startswith(("http://", "https://")):
        raise ValueError("URL must start with http:// or https://")
    return url.strip()
