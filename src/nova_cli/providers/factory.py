from __future__ import annotations

from nova_cli.config import ProviderProfile
from nova_cli.providers.base import ProviderAdapter
from nova_cli.providers.mock import MockProviderAdapter
from nova_cli.providers.openai_compatible import OpenAICompatibleAdapter


def create_provider(profile: ProviderProfile) -> ProviderAdapter:
    provider = profile.provider.lower()
    if provider == "mock":
        return MockProviderAdapter()

    if provider == "openai":
        return OpenAICompatibleAdapter(
            model=profile.model,
            api_key_env=profile.api_key_env or "OPENAI_API_KEY",
            base_url=profile.base_url or "https://api.openai.com/v1",
            temperature=profile.temperature,
        )

    if provider == "openrouter":
        return OpenAICompatibleAdapter(
            model=profile.model,
            api_key_env=profile.api_key_env or "OPENROUTER_API_KEY",
            base_url=profile.base_url or "https://openrouter.ai/api/v1",
            temperature=profile.temperature,
        )

    if provider == "ollama":
        return OpenAICompatibleAdapter(
            model=profile.model,
            api_key_env=profile.api_key_env or "",
            base_url=profile.base_url or "http://localhost:11434/v1",
            temperature=profile.temperature,
        )

    if provider == "anthropic":
        # If user sets custom OpenAI-compatible proxy endpoint, this works directly.
        # For native Anthropic API integration we keep MVP provider compatibility path.
        return OpenAICompatibleAdapter(
            model=profile.model,
            api_key_env=profile.api_key_env or "ANTHROPIC_API_KEY",
            base_url=profile.base_url or "https://api.openai.com/v1",
            temperature=profile.temperature,
        )

    if provider == "gemini":
        return OpenAICompatibleAdapter(
            model=profile.model,
            api_key_env=profile.api_key_env or "GEMINI_API_KEY",
            base_url=profile.base_url or "https://generativelanguage.googleapis.com/v1beta/openai",
            temperature=profile.temperature,
        )

    raise ValueError(f"Unsupported provider: {profile.provider}")
