from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    app_name: str
    environment: str
    port: int
    provider: str
    enable_rag: bool
    stt_provider: str
    tts_provider: str


def get_settings() -> Settings:
    return Settings(
        app_name=os.getenv("APP_NAME", "NexuS"),
        environment=os.getenv("APP_ENV", "development"),
        port=int(os.getenv("AI_SERVICE_PORT", "8000")),
        provider=os.getenv("AI_PROVIDER", "mock"),
        enable_rag=os.getenv("AI_ENABLE_RAG", "false").lower() == "true",
        stt_provider=os.getenv("AI_VOICE_STT_PROVIDER", "mock"),
        tts_provider=os.getenv("AI_VOICE_TTS_PROVIDER", "mock"),
    )

