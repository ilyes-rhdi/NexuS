from __future__ import annotations

from dataclasses import dataclass

from app.core.config import Settings
from app.core.errors import ProviderConfigError
from app.providers.base import (
    LLMProvider,
    LLMRequest,
    LLMResponse,
    SpeechToTextProviderRequest,
    SpeechToTextProviderResponse,
    STTProvider,
    TextToSpeechProviderRequest,
    TextToSpeechProviderResponse,
    TTSProvider,
)
from app.providers.http import HTTPLLMProvider, HTTPSTTProvider, HTTPTTSProvider
from app.providers.llm_builtin import AnthropicLLMProvider, GeminiLLMProvider, OpenAICompatibleLLMProvider
from app.providers.local_voice import LocalSTTProvider, LocalTTSProvider
from app.providers.mock import MockLLMProvider, MockSTTProvider, MockTTSProvider


class ResilientLLMProvider(LLMProvider):
    def __init__(self, primary: LLMProvider, fallback: LLMProvider | None = None) -> None:
        self.primary = primary
        self.fallback = fallback
        self.name = primary.name
        self.is_placeholder = primary.is_placeholder

    def generate(self, request: LLMRequest) -> LLMResponse:
        try:
            return self.primary.generate(request)
        except Exception as exc:
            if self.fallback is None:
                raise
            response = self.fallback.generate(request)
            response.fallback_used = True
            response.raw["fallback_reason"] = str(exc)
            return response


class ResilientSTTProvider(STTProvider):
    def __init__(self, primary: STTProvider, fallback: STTProvider | None = None) -> None:
        self.primary = primary
        self.fallback = fallback
        self.name = primary.name
        self.is_placeholder = primary.is_placeholder

    def transcribe(self, request: SpeechToTextProviderRequest) -> SpeechToTextProviderResponse:
        try:
            return self.primary.transcribe(request)
        except Exception as exc:
            if self.fallback is None:
                raise
            response = self.fallback.transcribe(request)
            response.fallback_used = True
            response.raw["fallback_reason"] = str(exc)
            return response


class ResilientTTSProvider(TTSProvider):
    def __init__(self, primary: TTSProvider, fallback: TTSProvider | None = None) -> None:
        self.primary = primary
        self.fallback = fallback
        self.name = primary.name
        self.is_placeholder = primary.is_placeholder

    def synthesize(self, request: TextToSpeechProviderRequest) -> TextToSpeechProviderResponse:
        try:
            return self.primary.synthesize(request)
        except Exception as exc:
            if self.fallback is None:
                raise
            response = self.fallback.synthesize(request)
            response.fallback_used = True
            response.raw["fallback_reason"] = str(exc)
            return response


@dataclass(frozen=True)
class ProviderBundle:
    llm: LLMProvider
    stt: STTProvider
    tts: TTSProvider


def _fallback_enabled(settings: Settings) -> bool:
    return settings.provider_fallback.lower() == "mock"


def _build_llm_provider(settings: Settings) -> LLMProvider:
    provider_name = settings.llm_provider.lower()
    fallback = MockLLMProvider() if _fallback_enabled(settings) and provider_name != "mock" else None

    def with_fallback(primary: LLMProvider) -> LLMProvider:
        if fallback is None:
            return primary
        return ResilientLLMProvider(primary, fallback=fallback)

    def require_api_key(provider_label: str) -> str | None:
        if settings.llm_api_key:
            return settings.llm_api_key
        if fallback is not None:
            return None
        raise ProviderConfigError(f"AI_API_KEY is required when AI_PROVIDER={provider_label}.")

    if provider_name == "mock":
        return MockLLMProvider()
    if provider_name == "openai":
        api_key = require_api_key("openai")
        if api_key is None and fallback is not None:
            return fallback
        return with_fallback(
            OpenAICompatibleLLMProvider(
                name="openai",
                base_url=settings.llm_base_url or "https://api.openai.com",
                path=settings.llm_chat_path,
                api_key=api_key,
                model=settings.llm_model or "gpt-4o-mini",
                timeout_seconds=settings.llm_timeout_seconds,
            )
        )
    if provider_name == "groq":
        api_key = require_api_key("groq")
        if api_key is None and fallback is not None:
            return fallback
        return with_fallback(
            OpenAICompatibleLLMProvider(
                name="groq",
                base_url=settings.llm_base_url or "https://api.groq.com/openai",
                path=settings.llm_chat_path,
                api_key=api_key,
                model=settings.llm_model or "llama-3.1-8b-instant",
                timeout_seconds=settings.llm_timeout_seconds,
            )
        )
    if provider_name == "openrouter":
        api_key = require_api_key("openrouter")
        if api_key is None and fallback is not None:
            return fallback
        return with_fallback(
            OpenAICompatibleLLMProvider(
                name="openrouter",
                base_url=settings.llm_base_url or "https://openrouter.ai/api",
                path=settings.llm_chat_path,
                api_key=api_key,
                model=settings.llm_model or "openai/gpt-4o-mini",
                timeout_seconds=settings.llm_timeout_seconds,
            )
        )
    if provider_name == "ollama":
        return with_fallback(
            OpenAICompatibleLLMProvider(
                name="ollama",
                base_url=settings.llm_base_url or "http://localhost:11434",
                path=settings.llm_chat_path,
                api_key=settings.llm_api_key,
                model=settings.llm_model or "llama3.1",
                timeout_seconds=settings.llm_timeout_seconds,
            )
        )
    if provider_name == "anthropic":
        api_key = require_api_key("anthropic")
        if api_key is None and fallback is not None:
            return fallback
        return with_fallback(
            AnthropicLLMProvider(
                base_url=settings.llm_base_url or "https://api.anthropic.com",
                path=settings.llm_chat_path,
                api_key=api_key,
                model=settings.llm_model or "claude-3-5-haiku-latest",
                timeout_seconds=settings.llm_timeout_seconds,
            )
        )
    if provider_name in {"google", "gemini"}:
        api_key = require_api_key("google")
        if api_key is None and fallback is not None:
            return fallback
        return with_fallback(
            GeminiLLMProvider(
                base_url=settings.llm_base_url or "https://generativelanguage.googleapis.com",
                path=settings.llm_chat_path or "/v1beta/models/{model}:generateContent",
                api_key=api_key,
                model=settings.llm_model or "gemini-2.5-flash",
                timeout_seconds=settings.llm_timeout_seconds,
            )
        )
    if provider_name == "http":
        if not settings.llm_base_url:
            if fallback is not None:
                return fallback
            raise ProviderConfigError("AI_LLM_BASE_URL is required when AI_LLM_PROVIDER=http.")
        if not settings.llm_model:
            if fallback is not None:
                return fallback
            raise ProviderConfigError("AI_LLM_MODEL is required when AI_LLM_PROVIDER=http.")

        return with_fallback(
            HTTPLLMProvider(
                base_url=settings.llm_base_url,
                path=settings.llm_chat_path,
                api_key=settings.llm_api_key,
                model=settings.llm_model,
                timeout_seconds=settings.llm_timeout_seconds,
            )
        )

    if fallback is not None:
        return fallback
    raise ProviderConfigError(
        f"Unsupported LLM provider: {settings.llm_provider}.",
        details={"provider": settings.llm_provider},
    )


def _build_stt_provider(settings: Settings) -> STTProvider:
    provider_name = settings.stt_provider.lower()
    fallback = MockSTTProvider() if _fallback_enabled(settings) and provider_name != "mock" else None

    def with_fallback(primary: STTProvider) -> STTProvider:
        if fallback is None:
            return primary
        return ResilientSTTProvider(primary, fallback=fallback)

    if provider_name == "mock":
        return MockSTTProvider()
    if provider_name == "local":
        return with_fallback(LocalSTTProvider())
    if provider_name == "http":
        if not settings.stt_base_url:
            if fallback is not None:
                return fallback
            raise ProviderConfigError("AI_STT_BASE_URL is required when AI_STT_PROVIDER=http.")

        return with_fallback(
            HTTPSTTProvider(
                base_url=settings.stt_base_url,
                path=settings.stt_path,
                api_key=settings.stt_api_key,
                timeout_seconds=settings.stt_timeout_seconds,
            )
        )

    if fallback is not None:
        return fallback
    raise ProviderConfigError(
        f"Unsupported STT provider: {settings.stt_provider}.",
        details={"provider": settings.stt_provider},
    )


def _build_tts_provider(settings: Settings) -> TTSProvider:
    provider_name = settings.tts_provider.lower()
    fallback = MockTTSProvider() if _fallback_enabled(settings) and provider_name != "mock" else None

    def with_fallback(primary: TTSProvider) -> TTSProvider:
        if fallback is None:
            return primary
        return ResilientTTSProvider(primary, fallback=fallback)

    if provider_name == "mock":
        return MockTTSProvider()
    if provider_name == "local":
        return with_fallback(LocalTTSProvider())
    if provider_name == "http":
        if not settings.tts_base_url:
            if fallback is not None:
                return fallback
            raise ProviderConfigError("AI_TTS_BASE_URL is required when AI_TTS_PROVIDER=http.")

        return with_fallback(
            HTTPTTSProvider(
                base_url=settings.tts_base_url,
                path=settings.tts_path,
                api_key=settings.tts_api_key,
                timeout_seconds=settings.tts_timeout_seconds,
            )
        )

    if fallback is not None:
        return fallback
    raise ProviderConfigError(
        f"Unsupported TTS provider: {settings.tts_provider}.",
        details={"provider": settings.tts_provider},
    )


def build_provider_bundle(settings: Settings) -> ProviderBundle:
    return ProviderBundle(
        llm=_build_llm_provider(settings),
        stt=_build_stt_provider(settings),
        tts=_build_tts_provider(settings),
    )
