from __future__ import annotations

from app.core.config import Settings
from app.providers.factory import build_provider_bundle
from app.runtime.service import AgentRuntime, build_agent_runtime


def build_test_settings(**overrides: object) -> Settings:
    defaults = dict(
        app_name="The Clinical Atelier",
        environment="test",
        port=8000,
        llm_provider="mock",
        llm_base_url=None,
        llm_api_key=None,
        llm_model="mock-model",
        llm_chat_path="/v1/generate",
        llm_timeout_seconds=10.0,
        llm_temperature=0.2,
        llm_max_tokens=None,
        stt_provider="mock",
        stt_base_url=None,
        stt_api_key=None,
        stt_path="/v1/transcribe",
        stt_timeout_seconds=10.0,
        tts_provider="mock",
        tts_base_url=None,
        tts_api_key=None,
        tts_path="/v1/synthesize",
        tts_timeout_seconds=10.0,
        tts_default_voice="calm-clinical",
        tts_default_audio_format="wav",
        provider_fallback="mock",
        enable_rag=False,
    )
    defaults.update(overrides)
    return Settings(**defaults)


def build_test_runtime(settings: Settings | None = None) -> AgentRuntime:
    runtime_settings = settings or build_test_settings()
    providers = build_provider_bundle(runtime_settings)
    return build_agent_runtime(runtime_settings, providers)
