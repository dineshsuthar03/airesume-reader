"""
Multi-Model LLM Service

Provides abstraction for multiple LLM providers:
- Groq (FREE - recommended)
- Google Gemini
- OpenAI

Uses factory pattern for provider selection.
"""

from abc import ABC, abstractmethod
from loguru import logger


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate text completion from prompt."""
        pass


class GroqProvider(LLMProvider):
    """Groq LLM provider (FREE - fast inference with Llama models)."""

    def __init__(self, api_key: str):
        try:
            from groq import Groq
            self.client = Groq(api_key=api_key)
            logger.info("Groq provider initialized")
        except ImportError:
            raise ImportError("groq package not installed. Run: pip install groq")

    def generate(self, prompt: str, model: str = "llama-3.3-70b-versatile", **kwargs) -> str:
        """Generate text using Groq API."""
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                **kwargs
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Groq API error: {str(e)}")
            raise


class GeminiProvider(LLMProvider):
    """Google Gemini LLM provider."""

    def __init__(self, api_key: str):
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-pro')
            logger.info("Gemini provider initialized")
        except ImportError:
            raise ImportError("google-generativeai package not installed. Run: pip install google-generativeai")

    def generate(self, prompt: str, **kwargs) -> str:
        """Generate text using Gemini API."""
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Gemini API error: {str(e)}")
            raise


class OpenAIProvider(LLMProvider):
    """OpenAI LLM provider."""

    def __init__(self, api_key: str):
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=api_key)
            logger.info("OpenAI provider initialized")
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai")

    def generate(self, prompt: str, model: str = "gpt-3.5-turbo", **kwargs) -> str:
        """Generate text using OpenAI API."""
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                **kwargs
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            raise


class LLMService:
    """
    LLM Service with provider abstraction.

    Supports multiple providers through factory pattern.
    """

    def __init__(self, provider: str, api_key: str):
        """
        Initialize LLM service with specified provider.

        Args:
            provider: Provider name ('groq', 'gemini', or 'openai')
            api_key: API key for the provider

        Raises:
            ValueError: If provider is not supported
        """
        self.provider_map = {
            "groq": GroqProvider,
            "gemini": GeminiProvider,
            "openai": OpenAIProvider,
        }

        if provider not in self.provider_map:
            raise ValueError(
                f"Unsupported provider: {provider}. "
                f"Supported providers: {', '.join(self.provider_map.keys())}"
            )

        self.provider = self.provider_map[provider](api_key)
        logger.info(f"LLMService initialized with provider: {provider}")

    def generate(self, prompt: str, **kwargs) -> str:
        """
        Generate text completion.

        Args:
            prompt: Input prompt
            **kwargs: Provider-specific parameters

        Returns:
            str: Generated text
        """
        return self.provider.generate(prompt, **kwargs)
