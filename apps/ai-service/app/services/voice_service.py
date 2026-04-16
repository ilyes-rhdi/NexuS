from __future__ import annotations

from app.models.schemas import (
    SpeechToTextRequest,
    SpeechToTextResponse,
    TextToSpeechRequest,
    TextToSpeechResponse,
)
from app.runtime.service import AgentRuntime


class VoiceService:
    def __init__(self, runtime: AgentRuntime) -> None:
        self.runtime = runtime

    def speech_to_text(self, request: SpeechToTextRequest) -> SpeechToTextResponse:
        return self.runtime.speech_to_text(request)

    def text_to_speech(self, request: TextToSpeechRequest) -> TextToSpeechResponse:
        return self.runtime.text_to_speech(request)
