"""
Multi-provider API client layer for Shahzada Email Generation Assistant.

The app supports several hosted text-generation providers and any compatible custom endpoint.
Users can paste a temporary API key in the sidebar or load it from a local .env file.
Secrets are not written to reports or output files.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Dict, List, Optional
from urllib.parse import urlparse


@dataclass(frozen=True)
class ProviderSpec:
    key: str
    label: str
    key_env: str
    default_model: str
    key_placeholder: str
    help_text: str
    base_url: Optional[str] = None
    requires_base_url: bool = False
    models: tuple[str, ...] = ()


PROVIDER_SPECS: Dict[str, ProviderSpec] = {
    "cohere": ProviderSpec(
        key="cohere",
        label="Cohere",
        key_env="COHERE_API_KEY",
        default_model="command-r7b-12-2024",
        key_placeholder="Paste Cohere key",
        help_text="Paste only your Cohere key. Choose the model from the dropdown.",
        base_url="https://api.cohere.ai/compatibility/v1",
        models=(
            "command-r7b-12-2024",
            "command-r-08-2024",
            "command-r-plus-08-2024",
            "command-a-03-2025",
            "command-a-plus-05-2026",
            "command-a-reasoning-08-2025",
            "command-a-translate-08-2025",
            "tiny-aya-global",
            "tiny-aya-fire",
            "tiny-aya-water",
            "tiny-aya-earth",
            "c4ai-aya-expanse-32b",
        ),
    ),
    "groq": ProviderSpec(
        key="groq",
        label="Groq",
        key_env="GROQ_API_KEY",
        default_model="llama-3.1-8b-instant",
        key_placeholder="Paste Groq key",
        help_text="Paste only your Groq key. Choose the model from the dropdown.",
        base_url="https://api.groq.com/openai/v1",
        models=(
            "llama-3.1-8b-instant",
            "llama-3.3-70b-versatile",
            "meta-llama/llama-4-scout-17b-16e-instruct",
            "meta-llama/llama-4-maverick-17b-128e-instruct",
            "qwen/qwen3-32b",
            "openai/gpt-oss-20b",
            "openai/gpt-oss-120b",
            "moonshotai/kimi-k2-instruct",
        ),
    ),
    "openrouter": ProviderSpec(
        key="openrouter",
        label="OpenRouter",
        key_env="OPENROUTER_API_KEY",
        default_model="openrouter/free",
        key_placeholder="Paste OpenRouter key",
        help_text="Paste only your OpenRouter key. The free router can pick an available free model.",
        base_url="https://openrouter.ai/api/v1",
        models=(
            "openrouter/free",
            "google/gemini-2.5-flash-lite",
            "google/gemini-2.5-flash",
            "openai/gpt-4o-mini",
            "anthropic/claude-3.5-haiku",
            "meta-llama/llama-3.1-8b-instruct",
            "mistralai/mistral-small",
        ),
    ),
    "google": ProviderSpec(
        key="google",
        label="Google AI Studio",
        key_env="GOOGLE_API_KEY",
        default_model="gemini-2.5-flash-lite",
        key_placeholder="Paste Google AI Studio key",
        help_text="Paste only your Google AI Studio key. Lightweight models are better for fast testing.",
        models=(
            "gemini-2.5-flash-lite",
            "gemini-2.5-flash",
            "gemini-2.5-pro",
            "gemini-2.0-flash-lite",
            "gemini-2.0-flash",
        ),
    ),
    "openai": ProviderSpec(
        key="openai",
        label="OpenAI",
        key_env="OPENAI_API_KEY",
        default_model="gpt-4.1-mini",
        key_placeholder="Paste OpenAI key",
        help_text="Paste only your OpenAI key. Choose the model from the dropdown.",
        models=(
            "gpt-4.1-mini",
            "gpt-4o-mini",
            "gpt-4.1",
            "gpt-4o",
            "o4-mini",
            "o3-mini",
        ),
    ),
    "anthropic": ProviderSpec(
        key="anthropic",
        label="Anthropic",
        key_env="ANTHROPIC_API_KEY",
        default_model="claude-3-5-haiku-latest",
        key_placeholder="Paste Anthropic key",
        help_text="Paste only your Anthropic key. Choose the model from the dropdown.",
        models=(
            "claude-3-5-haiku-latest",
            "claude-3-7-sonnet-latest",
            "claude-sonnet-4-5",
        ),
    ),
    "custom": ProviderSpec(
        key="custom",
        label="Company / Custom API",
        key_env="OPENAI_COMPATIBLE_API_KEY",
        default_model="your-model-name",
        key_placeholder="Paste company API key",
        help_text="For company/private OpenAI-compatible endpoints. You only need key, model, and base URL.",
        requires_base_url=True,
        models=("your-model-name",),
    ),
}


@dataclass
class ProviderSettings:
    provider: str = "groq"
    model: str = ""
    api_key: str = ""
    base_url: str = ""

    @property
    def spec(self) -> ProviderSpec:
        return PROVIDER_SPECS.get(self.provider, PROVIDER_SPECS["groq"])

    @property
    def resolved_model(self) -> str:
        return (self.model or self.spec.default_model).strip()

    @property
    def resolved_key(self) -> str:
        return (self.api_key or os.getenv(self.spec.key_env, "")).strip()

    @property
    def resolved_base_url(self) -> str:
        return (self.base_url or self.spec.base_url or "").strip()


def provider_labels() -> List[str]:
    return [spec.label for spec in PROVIDER_SPECS.values()]


def provider_key_from_label(label: str) -> str:
    for key, spec in PROVIDER_SPECS.items():
        if spec.label == label:
            return key
    return "groq"


def provider_model_options(provider: str) -> List[str]:
    """Return known model IDs for the selected provider.

    The list is intentionally stored in one backend place so the UI can show a
    dropdown and the user does not need to type model names manually.
    """
    spec = PROVIDER_SPECS.get(provider, PROVIDER_SPECS["cohere"])
    models = list(spec.models or (spec.default_model,))
    if spec.default_model not in models:
        models.insert(0, spec.default_model)
    return models




def get_settings(
    provider: str = "groq",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
) -> ProviderSettings:
    spec = PROVIDER_SPECS.get(provider, PROVIDER_SPECS["groq"])
    return ProviderSettings(
        provider=spec.key,
        model=(model or spec.default_model).strip(),
        api_key=(api_key or "").strip(),
        base_url=(base_url or spec.base_url or "").strip(),
    )


def validate_settings(settings: ProviderSettings) -> None:
    if settings.provider not in PROVIDER_SPECS:
        raise ValueError("Unsupported API provider selected.")
    if not settings.resolved_key:
        raise ValueError(f"{settings.spec.key_env} not found. Paste the key in the app sidebar or save it locally for evaluation.")
    if settings.spec.requires_base_url:
        base_url = settings.resolved_base_url
        parsed = urlparse(base_url)
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError("Custom provider base URL must be a valid HTTPS URL.")
    if settings.resolved_base_url:
        parsed = urlparse(settings.resolved_base_url)
        if parsed.scheme and parsed.scheme != "https":
            raise ValueError("Provider base URL must use HTTPS.")


def api_key_status(settings: ProviderSettings) -> str:
    if settings.api_key.strip():
        return "session"
    if os.getenv(settings.spec.key_env, "").strip():
        return "env"
    return "missing"


def _openai_compatible_text(settings: ProviderSettings, messages: list, max_tokens: int, temperature: float) -> str:
    try:
        from openai import OpenAI
    except Exception as exc:
        raise RuntimeError("The 'openai' package is required for this provider. Run: pip install -r requirements.txt") from exc

    kwargs = {"api_key": settings.resolved_key}
    if settings.resolved_base_url:
        kwargs["base_url"] = settings.resolved_base_url
    client = OpenAI(**kwargs)

    # Some compatible APIs prefer a developer role for system-level instructions.
    # Keep other providers unchanged.
    request_messages = messages
    if settings.provider == "cohere":
        request_messages = [
            {**msg, "role": "developer"} if msg.get("role") == "system" else msg
            for msg in messages
        ]

    response = client.chat.completions.create(
        model=settings.resolved_model,
        messages=request_messages,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return (response.choices[0].message.content or "").strip()


def _anthropic_text(settings: ProviderSettings, messages: list, max_tokens: int, temperature: float) -> str:
    try:
        import anthropic
    except Exception as exc:
        raise RuntimeError("The 'anthropic' package is required for Anthropic. Run: pip install -r requirements.txt") from exc

    system = ""
    user_messages = []
    for msg in messages:
        if msg.get("role") == "system":
            system = (system + "\n\n" + msg.get("content", "")).strip()
        else:
            role = "assistant" if msg.get("role") == "assistant" else "user"
            user_messages.append({"role": role, "content": msg.get("content", "")})

    client = anthropic.Anthropic(api_key=settings.resolved_key)
    response = client.messages.create(
        model=settings.resolved_model,
        max_tokens=max_tokens,
        temperature=temperature,
        system=system or None,
        messages=user_messages,
    )
    return (response.content[0].text or "").strip()


def _gemini_text(settings: ProviderSettings, messages: list, max_tokens: int, temperature: float) -> str:
    try:
        from google import genai
        from google.genai import types
    except Exception as exc:
        raise RuntimeError("The 'google-genai' package is required for Gemini. Run: pip install -r requirements.txt") from exc

    system_parts = []
    user_parts = []
    for msg in messages:
        content = msg.get("content", "")
        if msg.get("role") == "system":
            system_parts.append(content)
        else:
            prefix = "Assistant" if msg.get("role") == "assistant" else "User"
            user_parts.append(f"{prefix}: {content}")

    client = genai.Client(api_key=settings.resolved_key)
    config_kwargs = {
        "temperature": temperature,
        "max_output_tokens": max_tokens,
    }
    if system_parts:
        config_kwargs["system_instruction"] = "\n\n".join(system_parts)
    config = types.GenerateContentConfig(**config_kwargs)
    response = client.models.generate_content(
        model=settings.resolved_model,
        contents="\n\n".join(user_parts),
        config=config,
    )
    return (getattr(response, "text", "") or "").strip()


def generate_text(
    messages: list,
    provider: str = "groq",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    max_tokens: int = 1200,
    temperature: float = 0.35,
    max_retries: int = 2,
) -> str:
    """Generate text from the selected provider with small retry handling."""
    settings = get_settings(provider=provider, model=model, api_key=api_key, base_url=base_url)
    validate_settings(settings)

    last_exc: Optional[Exception] = None
    for attempt in range(max_retries + 1):
        try:
            if settings.provider == "anthropic":
                return _anthropic_text(settings, messages, max_tokens, temperature)
            if settings.provider == "google":
                return _gemini_text(settings, messages, max_tokens, temperature)
            return _openai_compatible_text(settings, messages, max_tokens, temperature)
        except Exception as exc:  # provider SDKs expose different transient error classes
            last_exc = exc
            message = str(exc).lower()
            transient = any(term in message for term in ["rate", "timeout", "temporarily", "overload", "overloaded", "529", "429", "503", "unavailable", "high demand", "service unavailable", "connection"])
            if not transient or attempt >= max_retries:
                raise
            time.sleep(1.2 * (2 ** attempt))
    raise last_exc or RuntimeError("Unknown generation error")
