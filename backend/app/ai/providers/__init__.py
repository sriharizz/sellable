from app.core.config import settings
from app.ai.provider import BaseAIProvider
from app.ai.providers.mock import MockAIProvider
from app.ai.providers.gemini import GeminiAIProvider
from app.ai.providers.openai import OpenAIProvider, GroqProvider


def get_ai_provider() -> BaseAIProvider:
    provider_name = settings.LLM_PROVIDER.lower()
    if provider_name == "gemini":
        return GeminiAIProvider()
    elif provider_name == "openai":
        return OpenAIProvider()
    elif provider_name == "groq":
        return GroqProvider()
    return MockAIProvider()


__all__ = [
    "BaseAIProvider",
    "MockAIProvider",
    "GeminiAIProvider",
    "OpenAIProvider",
    "GroqProvider",
    "get_ai_provider",
]
