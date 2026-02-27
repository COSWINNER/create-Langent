"""
OpenAI-compatible LLM provider.
Supports OpenAI, Azure OpenAI, and compatible services like Doubao, DeepSeek, etc.
"""

import os
from typing import Any, Dict, List, Optional

from langchain_openai import ChatOpenAI
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.callbacks import BaseCallbackHandler

from .base import BaseLLMProvider, LLMConfig


class OpenAIProvider(BaseLLMProvider):
    """
    OpenAI-compatible LLM provider.

    Supports:
    - OpenAI (https://api.openai.com/v1)
    - Azure OpenAI
    - Doubao (Volcengine Ark)
    - DeepSeek
    - Other OpenAI-compatible APIs
    """

    # Default base URLs for common providers
    DEFAULT_BASE_URLS = {
        "openai": "https://api.openai.com/v1",
        "doubao": "https://ark.cn-beijing.volces.com/api/v3",
        "deepseek": "https://api.deepseek.com/v1",
        "azure": "https://{resource}.openai.azure.com/openai/deployments/{deployment}",
    }

    # Supported models for each provider
    SUPPORTED_MODELS = {
        "openai": [
            "gpt-4o",
            "gpt-4o-mini",
            "gpt-4-turbo",
            "gpt-4",
            "gpt-3.5-turbo",
        ],
        "doubao": [
            "doubao-pro-32k",
            "doubao-pro-128k",
            "doubao-lite-32k",
            "doubao-lite-128k",
        ],
        "deepseek": [
            "deepseek-chat",
            "deepseek-coder",
        ],
    }

    def __init__(self, config: LLMConfig):
        super().__init__(config)

        # Set default base URL if not provided
        if not self.config.base_url:
            provider_key = self._detect_provider()
            self.config.base_url = self.DEFAULT_BASE_URLS.get(
                provider_key, "https://api.openai.com/v1"
            )

    def _detect_provider(self) -> str:
        """Detect provider from model name."""
        model_lower = self.config.model.lower()
        if model_lower.startswith("doubao"):
            return "doubao"
        if model_lower.startswith("deepseek"):
            return "deepseek"
        if model_lower.startswith("gpt"):
            return "openai"
        return "openai"

    def create_model(
        self, callbacks: Optional[List[BaseCallbackHandler]] = None
    ) -> BaseChatModel:
        """
        Create an OpenAI-compatible chat model instance.

        Args:
            callbacks: Optional list of callback handlers

        Returns:
            A ChatOpenAI instance
        """
        if not self.config.api_key:
            raise ValueError(
                f"API key not found for provider '{self.config.provider}'. "
                f"Set {self.config.api_key_env or 'OPENAI_API_KEY'} environment variable."
            )

        kwargs: Dict[str, Any] = {
            "model": self.config.model,
            "api_key": self.config.api_key,
            "temperature": self.config.temperature,
            "timeout": self.config.timeout,
            "streaming": True,
        }

        # Set base URL if provided
        if self.config.base_url:
            kwargs["base_url"] = self.config.base_url

        # Set max tokens
        if self.config.max_tokens:
            kwargs["max_tokens"] = self.config.max_tokens

        # Set top_p
        if self.config.top_p is not None:
            kwargs["top_p"] = self.config.top_p

        # Add callbacks
        if callbacks:
            kwargs["callbacks"] = callbacks

        # Handle extra params (for Doubao thinking feature, etc.)
        if self.config.extra_params:
            extra_body = {}
            if "thinking" in self.config.extra_params:
                extra_body["thinking"] = {
                    "type": self.config.extra_params["thinking"]
                }
            if extra_body:
                kwargs["extra_body"] = extra_body

        return ChatOpenAI(**kwargs)

    @staticmethod
    def get_supported_models() -> List[str]:
        """Get list of supported model names."""
        models = []
        for provider_models in OpenAIProvider.SUPPORTED_MODELS.values():
            models.extend(provider_models)
        return models


def create_openai_model(
    model: str,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
    timeout: int = 600,
    **kwargs,
) -> ChatOpenAI:
    """
    Convenience function to create an OpenAI model.

    Args:
        model: Model name
        api_key: API key (defaults to OPENAI_API_KEY env var)
        base_url: Base URL for API
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate
        timeout: Request timeout
        **kwargs: Additional arguments

    Returns:
        A ChatOpenAI instance
    """
    config = LLMConfig(
        provider="openai",
        model=model,
        api_key=api_key,
        base_url=base_url,
        temperature=temperature,
        max_tokens=max_tokens,
        timeout=timeout,
        extra_params=kwargs,
    )
    provider = OpenAIProvider(config)
    return provider.create_model()


__all__ = ["OpenAIProvider", "create_openai_model"]
