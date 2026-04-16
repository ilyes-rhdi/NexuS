from __future__ import annotations

import base64
import io
import os
import tempfile
import wave
from typing import Any

from app.core.errors import ProviderExecutionError
from app.providers.base import (
    STTProvider,
    SpeechToTextProviderRequest,
    SpeechToTextProviderResponse,
    TextToSpeechProviderRequest,
    TextToSpeechProviderResponse,
    TTSProvider,
)


class LocalSTTProvider(STTProvider):
    name = "local-stt"

    def transcribe(self, request: SpeechToTextProviderRequest) -> SpeechToTextProviderResponse:
        if request.mock_transcript:
            return SpeechToTextProviderResponse(
                provider=self.name,
                transcript=request.mock_transcript,
                language=request.language,
                raw={"mode": "local", "engine": "mock-transcript"},
            )

        if not request.audio_base64:
            raise ProviderExecutionError(
                "local-stt requires audio_base64 when mock_transcript is not provided.",
                details={"provider": self.name},
            )

        try:
            import speech_recognition as sr
        except ImportError as exc:
            raise ProviderExecutionError(
                "local-stt requires speechrecognition and pocketsphinx packages.",
                details={"provider": self.name, "hint": "pip install speechrecognition pocketsphinx"},
            ) from exc

        audio_bytes = self._decode_audio(request.audio_base64)
        duration_ms = self._duration_ms(audio_bytes)

        recognizer = sr.Recognizer()
        try:
            with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
                audio_data = recognizer.record(source)
            transcript = recognizer.recognize_sphinx(audio_data)
        except sr.UnknownValueError as exc:
            raise ProviderExecutionError(
                "local-stt could not decode intelligible speech from the provided audio.",
                details={"provider": self.name},
            ) from exc
        except Exception as exc:  # pragma: no cover - runtime-dependent audio errors
            raise ProviderExecutionError(
                "local-stt failed while processing audio.",
                details={"provider": self.name, "error": str(exc)},
            ) from exc

        if not transcript.strip():
            raise ProviderExecutionError(
                "local-stt produced an empty transcript.",
                details={"provider": self.name},
            )

        return SpeechToTextProviderResponse(
            provider=self.name,
            transcript=transcript.strip(),
            language=request.language,
            duration_ms=duration_ms,
            raw={"mode": "local", "engine": "pocketsphinx"},
        )

    def _decode_audio(self, audio_base64: str) -> bytes:
        try:
            return base64.b64decode(audio_base64)
        except Exception as exc:
            raise ProviderExecutionError(
                "local-stt received invalid base64 audio.",
                details={"provider": self.name},
            ) from exc

    def _duration_ms(self, audio_bytes: bytes) -> int | None:
        try:
            with wave.open(io.BytesIO(audio_bytes), "rb") as wav:
                frames = wav.getnframes()
                rate = wav.getframerate()
                if rate <= 0:
                    return None
                return int((frames / rate) * 1000)
        except Exception:
            return None


class LocalTTSProvider(TTSProvider):
    name = "local-tts"

    def synthesize(self, request: TextToSpeechProviderRequest) -> TextToSpeechProviderResponse:
        text = request.text.strip()
        if not text:
            raise ProviderExecutionError(
                "local-tts requires non-empty text.",
                details={"provider": self.name},
            )

        try:
            import pyttsx3
        except ImportError as exc:
            raise ProviderExecutionError(
                "local-tts requires pyttsx3.",
                details={"provider": self.name, "hint": "pip install pyttsx3"},
            ) from exc

        temp_path = ""
        selected_voice = request.voice
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                temp_path = temp_file.name

            engine = pyttsx3.init()
            selected_voice = self._select_voice(engine, request.voice)
            engine.save_to_file(text, temp_path)
            engine.runAndWait()
            engine.stop()

            with open(temp_path, "rb") as audio_file:
                audio_bytes = audio_file.read()
        except Exception as exc:  # pragma: no cover - platform TTS engines can fail variably
            raise ProviderExecutionError(
                "local-tts failed while synthesizing audio.",
                details={"provider": self.name, "error": str(exc)},
            ) from exc
        finally:
            if temp_path and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except OSError:
                    pass

        return TextToSpeechProviderResponse(
            provider=self.name,
            audio_text=text,
            voice=selected_voice,
            audio_format="wav",
            audio_base64=base64.b64encode(audio_bytes).decode("utf-8"),
            raw={"mode": "local", "engine": "pyttsx3", "requested_audio_format": request.audio_format},
        )

    def _select_voice(self, engine: Any, requested_voice: str | None) -> str | None:
        if not requested_voice:
            return None

        voice_key = requested_voice.lower()
        voices = engine.getProperty("voices") or []
        for voice in voices:
            voice_id = getattr(voice, "id", "")
            voice_name = getattr(voice, "name", "")
            if voice_key in str(voice_id).lower() or voice_key in str(voice_name).lower():
                engine.setProperty("voice", voice_id)
                return str(voice_name or voice_id)

        return requested_voice
