from __future__ import annotations

from app.models.schemas import (
    SpeechToTextRequest,
    SpeechToTextResponse,
    TextToSpeechRequest,
    TextToSpeechResponse,
)


class VoiceService:
    def __init__(self, stt_provider: str, tts_provider: str) -> None:
        self.stt_provider = stt_provider
        self.tts_provider = tts_provider

    def speech_to_text(self, request: SpeechToTextRequest) -> SpeechToTextResponse:
        transcript = request.mock_transcript or "Mock transcription placeholder."
        return SpeechToTextResponse(transcript=transcript, provider=self.stt_provider)

    def text_to_speech(self, request: TextToSpeechRequest) -> TextToSpeechResponse:
        return TextToSpeechResponse(audio_text=request.text, provider=self.tts_provider)

