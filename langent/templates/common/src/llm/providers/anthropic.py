"""
Anthropic Claude LLM provider.
"""

from typing import Any, Dict, List, Optional

from langchain_anthropic import ChatAnthropic
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.callbacks import BaseCallbackHandler

from .base import BaseLLMProvider, LLMConfig


class AnthropicProvider(BaseLLMProvider):
    """
    Anthropic Claude LLM provider.

    Supports Claude models:
    - claude-3-5-sonnet
    - claude-3-5-haiku
    - claude-3-opus
    - claude-3-sonnet
    - claude-3-haiku
    """

    SUPPORTED_MODELS = [
        "claude-3-5-sonnet-20241022",
        "claude-3-5-haiku-20241022",
        "claude-3-opus-20240229",
        "claude-3-sonnet-20240229",
        "claude-3-haiku-20240307",
        "claude-3-5-sonnet",
        "claude-3-5-haiku",
    ]

    def create_model(
        self, callbacks: Optional[List[BaseCallbackHandler]] = None
    ) -> BaseChatModel:
        """
        Create an Anthropic chat model instance.

        Args:
            callbacks: Optional list of callback handlers

        Returns:
            A ChatAnthropic instance
        """
        if not self.config.api_key:
            raise ValueError(
                f"API key not found for provider '{self.config.provider}'. "
                f"Set ANTHROPIC_API_KEY environment variable."
            )

        kwargs: Dict[str, Any] = {
            "model": self.config.model,
            "api_key": self.config.api_key,
            "temperature": self.config.temperature,
            "timeout": self.config.timeout,
        }

        # Set max tokens
        if self.config.max_tokens:
            kwargs["max_tokens"] = self.config.max_tokens

        # Set top_p
        if self.config.top_p is not None:
            kwargs["top_p"] = self.config.top_p

        # Add callbacks
        if callbacks:
            kwargs["callbacks"] = callbacks

        return ChatAnthropic(**kwargs)

    @staticmethod
    def get_supported_models() -> List[str]:
        """Get list of supported model names."""
        return AnthropicProvider.SUPPORTED_MODELS.copy()


def create_anthropic_model(
    model: str = "claude-3-5-sonnet-20241022",
    api_key: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
    timeout: int = 600,
    **kwargs,
) -> ChatAnthropic:
    """
    Convenience function to create an Anthropic model.

    Args:
        model: Model name
        api_key: API key (defaults to ANTHROPIC_API_KEY env var)
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate
        timeout: Request timeout
        **kwargs: Additional arguments

    Returns:
        A ChatAnthropic instance
    """
    config = LLMConfig(
        provider="anthropic",
        model=model,
        api_key=api_key,
        temperature=temperature,
        max_tokens=max_tokens,
        timeout=timeout,
        extra_params=kwargs,
    )
    provider = AnthropicProvider(config)
    return provider.create_model()


__all__ = ["AnthropicProvider", "create_anthropic_model"]
