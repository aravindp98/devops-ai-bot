"""Configuration management for AI DevOps Agent."""
import os
import yaml
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class Config:
    """Application configuration."""

    # NVIDIA API
    nvidia_api_key: str
    nvidia_api_url: str = "https://integrate.api.nvidia.com/v1/chat/completions"
    nvidia_model: str = "meta/llama-3.1-70b-instruct"

    # App
    log_level: str = "INFO"
    log_file: str = "logs/agent.log"
    memory_dir: str = "memory"
    max_memory_entries: int = 1000

    # AI behavior
    max_tokens: int = 2000
    temperature: float = 0.7
    top_p: float = 0.9

    # Features
    enable_shell_tools: bool = True
    enable_github_tools: bool = True
    enable_file_reader: bool = True

    # Team settings
    team_name: str = "DevOps Team"
    environment: str = "development"  # development, team, production

    def __post_init__(self):
        """Validate configuration after initialization."""
        if not self.nvidia_api_key:
            raise ValueError("NVIDIA_API_KEY environment variable is required")

        # Create necessary directories
        Path(self.memory_dir).mkdir(parents=True, exist_ok=True)
        Path(self.log_file).parent.mkdir(parents=True, exist_ok=True)


def load_config(config_file: Optional[str] = None) -> Config:
    """
    Load configuration from multiple sources with priority:
    1. Environment variables (.env file)
    2. YAML config file (if provided)
    3. Default config

    Args:
        config_file: Optional path to YAML config file

    Returns:
        Config object with merged settings
    """
    # Load environment variables from .env file
    env_file = Path(".env")
    if env_file.exists():
        load_dotenv(env_file)

    # Load from YAML if provided
    yaml_config = {}
    if config_file:
        config_path = Path(config_file)
        if config_path.exists():
            with open(config_path, "r") as f:
                yaml_config = yaml.safe_load(f) or {}
    else:
        # Try default config location
        default_config = Path("config/default.yaml")
        if default_config.exists():
            with open(default_config, "r") as f:
                yaml_config = yaml.safe_load(f) or {}

    # Merge: env vars override YAML, which overrides defaults
    config_dict = {
        # Defaults
        "nvidia_api_url": "https://integrate.api.nvidia.com/v1/chat/completions",
        "nvidia_model": "meta/llama-3.1-70b-instruct",
        "log_level": "INFO",
        "log_file": "logs/agent.log",
        "memory_dir": "memory",
        "max_memory_entries": 1000,
        "max_tokens": 2000,
        "temperature": 0.7,
        "top_p": 0.9,
        "enable_shell_tools": True,
        "enable_github_tools": True,
        "enable_file_reader": True,
        "team_name": "DevOps Team",
        "environment": "development",
    }

    # Override with YAML config
    config_dict.update(yaml_config)

    # Override with environment variables
    nvidia_api_key = os.getenv("NVIDIA_API_KEY")
    if nvidia_api_key:
        config_dict["nvidia_api_key"] = nvidia_api_key

    for env_key in [
        "NVIDIA_API_URL", "NVIDIA_MODEL", "LOG_LEVEL", "LOG_FILE",
        "MEMORY_DIR", "MAX_MEMORY_ENTRIES", "MAX_TOKENS",
        "TEMPERATURE", "TOP_P", "TEAM_NAME", "ENVIRONMENT"
    ]:
        value = os.getenv(env_key)
        if value:
            config_key = env_key.lower()
            # Type conversion
            if config_key in ["max_memory_entries", "max_tokens"]:
                config_dict[config_key] = int(value)
            elif config_key in ["temperature", "top_p"]:
                config_dict[config_key] = float(value)
            elif config_key in ["enable_shell_tools", "enable_github_tools", "enable_file_reader"]:
                config_dict[config_key] = value.lower() in ["true", "1", "yes"]
            else:
                config_dict[config_key] = value

    return Config(**config_dict)


def get_config() -> Config:
    """Get or create global config instance."""
    if not hasattr(get_config, "_instance"):
        get_config._instance = load_config()
    return get_config._instance
