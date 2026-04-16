from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field


class LLMMessage(BaseModel):
    role: str
    content: str


class LLMRequest(BaseModel):
    model: str | None = None
    messages: list[LLMMessage] = Field(default_factory=list)
    response_format: str = "text"
    json_schema: dict[str, Any] | None = None
    schema_name: str | None = None
    temperature: float | None = None
    max_tokens: int | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class TokenUsage(BaseModel):
    input_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None


class LLMResponse(BaseModel):
    provider: str
    model: str | None = None
    content: str
    structured_content: dict[str, Any] | None = None
    finish_reason: str | None = None
    usage: TokenUsage | None = None
    raw: dict[str, Any] = Field(default_factory=dict)
    fallback_used: bool = False


class SpeechToTextProviderRequest(BaseModel):
    audio_base64: str | None = None
    mime_type: str | None = None
    language: str | None = None
    mock_transcript: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class SpeechToTextProviderResponse(BaseModel):
    provider: str
    transcript: str
    language: str | None = None
    duration_ms: int | None = None
    raw: dict[str, Any] = Field(default_factory=dict)
    fallback_used: bool = False


class TextToSpeechProviderRequest(BaseModel):
    text: str
    voice: str | None = None
    audio_format: str | None = None
    sample_rate_hz: int | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class TextToSpeechProviderResponse(BaseModel):
    provider: str
    audio_text: str
    voice: str | None = None
    audio_format: str | None = None
    audio_base64: str | None = None
    raw: dict[str, Any] = Field(default_factory=dict)
    fallback_used: bool = False


class LLMProvider(ABC):
    name: str
    is_placeholder: bool = False

    @abstractmethod
    def generate(self, request: LLMRequest) -> LLMResponse:
        raise NotImplementedError


class STTProvider(ABC):
    name: str
    is_placeholder: bool = False

    @abstractmethod
    def transcribe(self, request: SpeechToTextProviderRequest) -> SpeechToTextProviderResponse:
        raise NotImplementedError


class TTSProvider(ABC):
    name: str
    is_placeholder: bool = False

    @abstractmethod
    def synthesize(self, request: TextToSpeechProviderRequest) -> TextToSpeechProviderResponse:
        raise NotImplementedError
