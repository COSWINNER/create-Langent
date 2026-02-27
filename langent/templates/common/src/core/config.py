"""
Configuration management module.
Provides unified configuration loading from environment variables and files.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

# Default configuration paths
DEFAULT_WORKSPACE_PATH = os.getcwd()
DEFAULT_CONFIG_DIR = "config"


class Config:
    """
    Unified configuration manager.

    Loads configuration from:
    1. Environment variables
    2. Configuration files in config/ directory
    """

    def __init__(self, workspace_path: Optional[str] = None):
        """
        Initialize the configuration manager.

        Args:
            workspace_path: Path to the workspace directory
        """
        self._workspace_path = workspace_path or os.getenv(
            "WORKSPACE_PATH", DEFAULT_WORKSPACE_PATH
        )
        self._config_dir = os.path.join(self._workspace_path, DEFAULT_CONFIG_DIR)
        self._cache: Dict[str, Any] = {}

    @property
    def workspace_path(self) -> str:
        """Get the workspace path."""
        return self._workspace_path

    @property
    def config_dir(self) -> str:
        """Get the configuration directory path."""
        return self._config_dir

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value.

        Search order:
        1. Environment variables
        2. Cached configuration
        3. Default value

        Args:
            key: Configuration key (supports dot notation for nested keys)
            default: Default value if not found

        Returns:
            The configuration value or default
        """
        # First check environment variable (with underscores)
        env_key = key.upper().replace(".", "_")
        if env_key in os.environ:
            return os.environ[env_key]

        # Check cache
        if key in self._cache:
            return self._cache[key]

        return default

    def get_from_file(
        self, filename: str, key: Optional[str] = None, default: Any = None
    ) -> Any:
        """
        Load configuration from a JSON file.

        Args:
            filename: Name of the config file (e.g., "providers.json")
            key: Optional key to extract from the JSON (supports dot notation)
            default: Default value if not found

        Returns:
            The configuration value or default
        """
        cache_key = f"file:{filename}"
        if key:
            cache_key += f":{key}"

        if cache_key in self._cache:
            return self._cache[cache_key]

        file_path = os.path.join(self._config_dir, filename)
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return default

        result = data
        if key:
            for part in key.split("."):
                if isinstance(result, dict) and part in result:
                    result = result[part]
                else:
                    return default

        self._cache[cache_key] = result
        return result

    def get_llm_config(self, agent_name: str = "default") -> Dict[str, Any]:
        """
        Get LLM configuration for a specific agent.

        Args:
            agent_name: Name of the agent

        Returns:
            LLM configuration dictionary
        """
        # Try agent-specific config first
        agent_config = self.get_from_file(
            f"llm/agents/{agent_name}.json", default=None
        )
        if agent_config is None:
            agent_config = self.get_from_file("llm/agents/default.json", default={})

        # Merge with provider config
        provider_name = agent_config.get("llm", {}).get("provider", "openai")
        provider_config = self.get_from_file(
            "llm/providers.json", f"providers.{provider_name}", default={}
        )

        return {
            "agent": agent_config,
            "provider": provider_config,
        }

    def reload(self) -> None:
        """Clear the configuration cache."""
        self._cache.clear()

    def set(self, key: str, value: Any) -> None:
        """
        Set a configuration value in the cache.

        Args:
            key: Configuration key
            value: Value to set
        """
        self._cache[key] = value


# Global configuration instance
_global_config: Optional[Config] = None


def get_config(workspace_path: Optional[str] = None) -> Config:
    """
    Get the global configuration instance.

    Args:
        workspace_path: Optional workspace path (only used on first call)

    Returns:
        The global Config instance
    """
    global _global_config
    if _global_config is None:
        _global_config = Config(workspace_path)
    return _global_config


def reload_config() -> None:
    """Reload the global configuration."""
    global _global_config
    if _global_config is not None:
        _global_config.reload()


__all__ = ["Config", "get_config", "reload_config"]
