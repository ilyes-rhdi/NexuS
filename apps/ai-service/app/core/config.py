from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class Settings:
    app_name: str
    environment: str
    port: int
    llm_provider: str
    llm_base_url: str | None
    llm_api_key: str | None
    llm_model: str | None
    llm_chat_path: str
    llm_timeout_seconds: float
    llm_temperature: float
    llm_max_tokens: int | None
    stt_provider: str
    stt_base_url: str | None
    stt_api_key: str | None
    stt_path: str
    stt_timeout_seconds: float
    tts_provider: str
    tts_base_url: str | None
    tts_api_key: str | None
    tts_path: str
    tts_timeout_seconds: float
    tts_default_voice: str | None
    tts_default_audio_format: str
    provider_fallback: str
    enable_rag: bool


def _env(key: str, fallback: str | None = None) -> str | None:
    value = os.getenv(key)
    if value is None or value == "":
        return fallback
    return value


def _env_float(key: str, fallback: float) -> float:
    raw_value = _env(key)
    return fallback if raw_value is None else float(raw_value)


def _env_int(key: str, fallback: int | None = None) -> int | None:
    raw_value = _env(key)
    if raw_value is None:
        return fallback
    return int(raw_value)


def _env_bool(key: str, fallback: bool = False) -> bool:
    raw_value = _env(key)
    if raw_value is None:
        return fallback
    return raw_value.lower() in {"1", "true", "yes", "on"}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    llm_provider = _env("AI_LLM_PROVIDER", _env("AI_PROVIDER", "mock")) or "mock"

    llm_base_url = _env("AI_LLM_BASE_URL", _env("AI_BASE_URL", _env("AI_OPENAI_BASE_URL")))
    llm_api_key = _env("AI_LLM_API_KEY", _env("AI_API_KEY", _env("AI_OPENAI_API_KEY")))
    llm_model = _env("AI_LLM_MODEL", _env("AI_MODEL", _env("AI_OPENAI_MODEL")))

    provider_name = llm_provider.lower()
    if provider_name == "anthropic":
        default_llm_path = "/v1/messages"
    elif provider_name in {"google", "gemini"}:
        default_llm_path = "/v1beta/models/{model}:generateContent"
    else:
        default_llm_path = "/v1/chat/completions"

    return Settings(
        app_name=_env("APP_NAME", "The Clinical Atelier") or "The Clinical Atelier",
        environment=_env("APP_ENV", "development") or "development",
        port=int(_env("AI_SERVICE_PORT", "8000") or "8000"),
        llm_provider=llm_provider,
        llm_base_url=llm_base_url,
        llm_api_key=llm_api_key,
        llm_model=llm_model,
        llm_chat_path=_env("AI_LLM_CHAT_PATH", default_llm_path) or default_llm_path,
        llm_timeout_seconds=_env_float("AI_LLM_TIMEOUT_SECONDS", 45.0),
        llm_temperature=_env_float("AI_LLM_TEMPERATURE", 0.2),
        llm_max_tokens=_env_int("AI_LLM_MAX_TOKENS"),
        stt_provider=_env("AI_STT_PROVIDER", _env("AI_VOICE_STT_PROVIDER", "local")) or "local",
        stt_base_url=_env("AI_STT_BASE_URL"),
        stt_api_key=_env("AI_STT_API_KEY"),
        stt_path=_env("AI_STT_PATH", "/v1/transcribe") or "/v1/transcribe",
        stt_timeout_seconds=_env_float("AI_STT_TIMEOUT_SECONDS", 45.0),
        tts_provider=_env("AI_TTS_PROVIDER", _env("AI_VOICE_TTS_PROVIDER", "local")) or "local",
        tts_base_url=_env("AI_TTS_BASE_URL"),
        tts_api_key=_env("AI_TTS_API_KEY"),
        tts_path=_env("AI_TTS_PATH", "/v1/synthesize") or "/v1/synthesize",
        tts_timeout_seconds=_env_float("AI_TTS_TIMEOUT_SECONDS", 45.0),
        tts_default_voice=_env("AI_TTS_DEFAULT_VOICE"),
        tts_default_audio_format=_env("AI_TTS_DEFAULT_AUDIO_FORMAT", "wav") or "wav",
        provider_fallback=_env("AI_PROVIDER_FALLBACK", "mock") or "mock",
        enable_rag=_env_bool("AI_ENABLE_RAG", False),
    )
