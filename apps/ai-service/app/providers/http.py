from __future__ import annotations

import json
from typing import Any

import httpx

from app.core.errors import ProviderExecutionError
from app.providers.base import (
    LLMProvider,
    LLMRequest,
    LLMResponse,
    SpeechToTextProviderRequest,
    SpeechToTextProviderResponse,
    STTProvider,
    TextToSpeechProviderRequest,
    TextToSpeechProviderResponse,
    TokenUsage,
    TTSProvider,
)


def _extract_json_object(raw_content: str) -> dict[str, Any] | None:
    if not raw_content:
        return None

    try:
        decoded = json.loads(raw_content)
    except json.JSONDecodeError:
        decoded = None

    if isinstance(decoded, dict):
        return decoded

    start = raw_content.find("{")
    end = raw_content.rfind("}")
    if start < 0 or end <= start:
        return None

    snippet = raw_content[start : end + 1]
    try:
        decoded = json.loads(snippet)
    except json.JSONDecodeError:
        return None

    return decoded if isinstance(decoded, dict) else None


class _HTTPProviderBase:
    def __init__(
        self,
        *,
        name: str,
        base_url: str,
        path: str,
        api_key: str | None,
        timeout_seconds: float,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.name = name
        self.base_url = base_url.rstrip("/")
        self.path = path if path.startswith("/") else f"/{path}"
        self.api_key = api_key
        self.client = httpx.Client(
            base_url=self.base_url,
            timeout=timeout_seconds,
            transport=transport,
        )

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
            headers["X-API-Key"] = self.api_key
        return headers

    def _post_json(self, payload: dict[str, Any]) -> dict[str, Any]:
        try:
            response = self.client.post(self.path, headers=self._headers(), json=payload)
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise ProviderExecutionError(
                f"{self.name} returned HTTP {exc.response.status_code}.",
                details={"provider": self.name, "status_code": exc.response.status_code},
            ) from exc
        except httpx.HTTPError as exc:
            raise ProviderExecutionError(
                f"{self.name} request failed.",
                details={"provider": self.name, "error": str(exc)},
            ) from exc

        try:
            payload = response.json()
        except json.JSONDecodeError as exc:
            raise ProviderExecutionError(
                f"{self.name} returned invalid JSON.",
                details={"provider": self.name},
            ) from exc

        if not isinstance(payload, dict):
            raise ProviderExecutionError(
                f"{self.name} returned an unexpected response shape.",
                details={"provider": self.name},
            )

        return payload


class HTTPLLMProvider(_HTTPProviderBase, LLMProvider):
    def __init__(
        self,
        *,
        base_url: str,
        path: str,
        api_key: str | None,
        model: str | None,
        timeout_seconds: float,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        super().__init__(
            name="http-llm",
            base_url=base_url,
            path=path,
            api_key=api_key,
            timeout_seconds=timeout_seconds,
            transport=transport,
        )
        self.model = model

    def generate(self, request: LLMRequest) -> LLMResponse:
        payload = self._post_json(
            {
                "model": request.model or self.model,
                "messages": [message.model_dump() for message in request.messages],
                "response_format": {
                    "type": request.response_format,
                    "schema_name": request.schema_name,
                    "schema": request.json_schema,
                },
                "temperature": request.temperature,
                "max_tokens": request.max_tokens,
                "metadata": request.metadata,
            }
        )

        content = str(payload.get("content") or payload.get("text") or "")
        structured_content = payload.get("structured_content") or payload.get("json")
        if structured_content is None and request.response_format != "text":
            structured_content = _extract_json_object(content)

        usage_payload = payload.get("usage")
        usage = None
        if isinstance(usage_payload, dict):
            usage = TokenUsage.model_validate(usage_payload)

        return LLMResponse(
            provider=self.name,
            model=str(payload.get("model") or request.model or self.model or ""),
            content=content,
            structured_content=structured_content if isinstance(structured_content, dict) else None,
            finish_reason=payload.get("finish_reason"),
            usage=usage,
            raw=payload,
        )


class HTTPSTTProvider(_HTTPProviderBase, STTProvider):
    def __init__(
        self,
        *,
        base_url: str,
        path: str,
        api_key: str | None,
        timeout_seconds: float,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        super().__init__(
            name="http-stt",
            base_url=base_url,
            path=path,
            api_key=api_key,
            timeout_seconds=timeout_seconds,
            transport=transport,
        )

    def transcribe(self, request: SpeechToTextProviderRequest) -> SpeechToTextProviderResponse:
        payload = self._post_json(request.model_dump())
        transcript = str(payload.get("transcript") or payload.get("text") or "")
        if not transcript:
            raise ProviderExecutionError(
                "http-stt did not return a transcript.",
                details={"provider": self.name},
            )

        return SpeechToTextProviderResponse(
            provider=self.name,
            transcript=transcript,
            language=payload.get("language"),
            duration_ms=payload.get("duration_ms"),
            raw=payload,
        )


class HTTPTTSProvider(_HTTPProviderBase, TTSProvider):
    def __init__(
        self,
        *,
        base_url: str,
        path: str,
        api_key: str | None,
        timeout_seconds: float,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        super().__init__(
            name="http-tts",
            base_url=base_url,
            path=path,
            api_key=api_key,
            timeout_seconds=timeout_seconds,
            transport=transport,
        )

    def synthesize(self, request: TextToSpeechProviderRequest) -> TextToSpeechProviderResponse:
        payload = self._post_json(request.model_dump())
        return TextToSpeechProviderResponse(
            provider=self.name,
            audio_text=str(payload.get("audio_text") or request.text),
            voice=payload.get("voice") or request.voice,
            audio_format=payload.get("audio_format") or request.audio_format,
            audio_base64=payload.get("audio_base64"),
            raw=payload,
        )
