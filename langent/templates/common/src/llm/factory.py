"""
LLM factory for creating model instances.
Provides a unified interface for creating LLM instances from different providers.
"""

import os
from typing import Any, Dict, List, Optional

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.callbacks import BaseCallbackHandler

from .providers import BaseLLMProvider, LLMConfig
from .providers.openai import OpenAIProvider
from .providers.anthropic import AnthropicProvider


class LLMFactory:
    """
    Factory for creating LLM instances.

    Supports multiple providers:
    - openai: OpenAI and compatible APIs (Doubao, DeepSeek, etc.)
    - anthropic: Anthropic Claude
    """

    # Registry of available providers
    _providers: Dict[str, type] = {
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
    }

    # Cache for provider instances
    _provider_cache: Dict[str, BaseLLMProvider] = {}

    @classmethod
    def register_provider(cls, name: str, provider_class: type) -> None:
        """
        Register a new LLM provider.

        Args:
            name: Provider name
            provider_class: Provider class (subclass of BaseLLMProvider)
        """
        if not issubclass(provider_class, BaseLLMProvider):
            raise TypeError(f"{provider_class} must be a subclass of BaseLLMProvider")
        cls._providers[name.lower()] = provider_class

    @classmethod
    def create_llm(
        cls,
        provider: str,
        model: str,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        top_p: Optional[float] = None,
        timeout: int = 600,
        extra_params: Optional[Dict[str, Any]] = None,
        callbacks: Optional[List[BaseCallbackHandler]] = None,
    ) -> BaseChatModel:
        """
        Create an LLM instance.

        Args:
            provider: Provider name (openai, anthropic, etc.)
            model: Model identifier
            api_key: API key for authentication
            base_url: Base URL for API (OpenAI-compatible providers)
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            top_p: Nucleus sampling parameter
            timeout: Request timeout in seconds
            extra_params: Additional provider-specific parameters
            callbacks: Optional list of callback handlers

        Returns:
            A BaseChatModel instance

        Raises:
            ValueError: If provider is not supported
        """
        provider_key = provider.lower()
        if provider_key not in cls._providers:
            raise ValueError(
                f"Unsupported provider: '{provider}'. "
                f"Supported providers: {list(cls._providers.keys())}"
            )

        config = LLMConfig(
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=top_p,
            timeout=timeout,
            extra_params=extra_params or {},
        )

        provider_instance = cls._providers[provider_key](config)
        return provider_instance.create_model(callbacks=callbacks)

    @classmethod
    def create_from_config(cls, config: LLMConfig) -> BaseChatModel:
        """
        Create an LLM instance from an LLMConfig.

        Args:
            config: LLM configuration

        Returns:
            A BaseChatModel instance
        """
        provider_key = config.provider.lower()
        if provider_key not in cls._providers:
            raise ValueError(
                f"Unsupported provider: '{config.provider}'. "
                f"Supported providers: {list(cls._providers.keys())}"
            )

        provider_instance = cls._providers[provider_key](config)
        return provider_instance.create_model()

    @classmethod
    def create_for_agent(
        cls,
        agent_name: str = "default",
        config_path: Optional[str] = None,
        callbacks: Optional[List[BaseCallbackHandler]] = None,
    ) -> BaseChatModel:
        """
        Create an LLM instance for a specific agent.

        Loads configuration from config/llm/agents/{agent_name}.json

        Args:
            agent_name: Name of the agent
            config_path: Optional path to config directory
            callbacks: Optional list of callback handlers

        Returns:
            A BaseChatModel instance
        """
        from src.core.config import get_config

        cfg = get_config(config_path)
        llm_config_data = cfg.get_llm_config(agent_name)

        # Extract agent LLM config
        agent_llm = llm_config_data.get("agent", {}).get("llm", {})

        # Get provider name from agent config
        provider_name = agent_llm.get("provider", "openai")
        provider_data = llm_config_data.get("provider", {})

        # Get provider type (defaults to provider name if not specified)
        provider_type = provider_data.get("type", provider_name)

        # Build LLM config
        llm_config = LLMConfig(
            provider=provider_name,  # Keep original provider name for api_key lookup
            model=agent_llm.get("model", "gpt-4o-mini"),
            api_key_env=provider_data.get("api_key_env"),
            base_url=provider_data.get("base_url"),
            temperature=agent_llm.get("temperature", 0.7),
            max_tokens=agent_llm.get("max_tokens") or agent_llm.get("max_completion_tokens"),
            top_p=agent_llm.get("top_p"),
            timeout=agent_llm.get("timeout", 600),
            extra_params={
                "thinking": agent_llm.get("thinking"),
            },
        )

        # Use provider type to select the actual provider class
        provider_type_key = provider_type.lower()
        if provider_type_key not in cls._providers:
            raise ValueError(
                f"Unsupported provider type: '{provider_type}'. "
                f"Supported types: {list(cls._providers.keys())}"
            )

        provider_instance = cls._providers[provider_type_key](llm_config)
        return provider_instance.create_model(callbacks=callbacks)

    @classmethod
    def get_supported_providers(cls) -> List[str]:
        """Get list of supported provider names."""
        return list(cls._providers.keys())

    @classmethod
    def get_supported_models(cls, provider: str) -> List[str]:
        """
        Get list of supported models for a provider.

        Args:
            provider: Provider name

        Returns:
            List of supported model names
        """
        provider_key = provider.lower()
        if provider_key not in cls._providers:
            return []
        provider_cls = cls._providers[provider_key]
        return provider_cls.get_supported_models()

    @classmethod
    def clear_cache(cls) -> None:
        """Clear the provider cache."""
        cls._provider_cache.clear()


# Convenience functions
def create_llm(provider: str, model: str, **kwargs) -> BaseChatModel:
    """Create an LLM instance (convenience function)."""
    return LLMFactory.create_llm(provider, model, **kwargs)


def create_for_agent(agent_name: str = "default", **kwargs) -> BaseChatModel:
    """Create an LLM instance for an agent (convenience function)."""
    return LLMFactory.create_for_agent(agent_name, **kwargs)


__all__ = [
    "LLMFactory",
    "create_llm",
    "create_for_agent",
]
