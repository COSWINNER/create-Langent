"""
Base LLM provider interface.
"""

import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from langchain_core.language_models.chat_models import BaseChatModel


@dataclass
class LLMConfig:
    """
    Configuration for an LLM provider.

    Attributes:
        provider: Provider name (e.g., "openai", "anthropic")
        model: Model identifier (e.g., "gpt-4o-mini", "claude-3-5-sonnet")
        api_key: API key for authentication
        base_url: Base URL for API endpoints (for OpenAI-compatible providers)
        temperature: Sampling temperature (0.0 to 1.0)
        max_tokens: Maximum tokens to generate
        top_p: Nucleus sampling parameter
        timeout: Request timeout in seconds
        extra_params: Additional provider-specific parameters
    """

    provider: str
    model: str
    api_key: Optional[str] = None
    api_key_env: Optional[str] = None
    base_url: Optional[str] = None
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    top_p: Optional[float] = None
    timeout: int = 600
    extra_params: Dict[str, Any] = None

    def __post_init__(self):
        if self.extra_params is None:
            self.extra_params = {}

        # Resolve API key from environment if not provided
        if self.api_key is None and self.api_key_env:
            self.api_key = os.getenv(self.api_key_env)

        # Default to common environment variable names
        if self.api_key is None:
            env_var_map = {
                "openai": ["OPENAI_API_KEY", "LLM_API_KEY"],
                "anthropic": ["ANTHROPIC_API_KEY", "LLM_API_KEY"],
                "doubao": ["DOUBAO_API_KEY", "LLM_API_KEY"],
            }
            for env_key in env_var_map.get(self.provider.lower(), ["LLM_API_KEY"]):
                self.api_key = os.getenv(env_key)
                if self.api_key:
                    break

    @classmethod
    def from_dict(cls, config: Dict[str, Any]) -> "LLMConfig":
        """Create LLMConfig from a dictionary."""
        provider = config.get("provider", "openai")
        model = config.get("model", "gpt-4o-mini")

        return cls(
            provider=provider,
            model=model,
            api_key=config.get("api_key"),
            api_key_env=config.get("api_key_env"),
            base_url=config.get("base_url"),
            temperature=config.get("temperature", 0.7),
            max_tokens=config.get("max_tokens") or config.get("max_completion_tokens"),
            top_p=config.get("top_p"),
            timeout=config.get("timeout", 600),
            extra_params=config.get("extra_params", {}),
        )


class BaseLLMProvider(ABC):
    """
    Base class for LLM providers.

    Each provider implements the create_model method to return
    a LangChain-compatible chat model instance.
    """

    def __init__(self, config: LLMConfig):
        """
        Initialize the provider.

        Args:
            config: LLM configuration
        """
        self.config = config
        self._model: Optional[BaseChatModel] = None

    @abstractmethod
    def create_model(self) -> BaseChatModel:
        """
        Create a LangChain chat model instance.

        Returns:
            A BaseChatModel instance configured with the provider's settings
        """
        pass

    @property
    def model(self) -> BaseChatModel:
        """Get or create the model instance (cached)."""
        if self._model is None:
            self._model = self.create_model()
        return self._model

    def get_config(self) -> LLMConfig:
        """Get the provider configuration."""
        return self.config

    @staticmethod
    @abstractmethod
    def get_supported_models() -> List[str]:
        """Get list of supported model names."""
        pass


__all__ = ["BaseLLMProvider", "LLMConfig"]
