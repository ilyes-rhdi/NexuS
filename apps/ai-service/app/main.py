from __future__ import annotations

from fastapi import FastAPI

from app.api.routes import build_router
from app.core.config import get_settings
from app.services.voice_service import VoiceService

settings = get_settings()
voice_service = VoiceService(settings.stt_provider, settings.tts_provider)

app = FastAPI(
    title=f"{settings.app_name} AI Service",
    version="0.1.0",
    description="AI orchestration service for the NexuS medical education MVP.",
)
app.include_router(build_router(voice_service))

