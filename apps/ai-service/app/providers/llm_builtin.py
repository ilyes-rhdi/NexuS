from __future__ import annotations

import json
from typing import Any

import httpx

from app.core.errors import ProviderExecutionError
from app.providers.base import LLMMessage, LLMProvider, LLMRequest, LLMResponse, TokenUsage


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


def _content_to_text(value: Any) -> str:
    if isinstance(value, str):
        return value

    if isinstance(value, list):
        segments: list[str] = []
        for item in value:
            if isinstance(item, dict) and item.get("type") == "text":
                text = item.get("text")
                if isinstance(text, str):
                    segments.append(text)
            elif isinstance(item, str):
                segments.append(item)
        return "\n".join(segment for segment in segments if segment)

    if isinstance(value, dict):
        text = value.get("text")
        if isinstance(text, str):
            return text

    return ""


class _JSONHTTPClient:
    def __init__(
        self,
        *,
        provider_name: str,
        base_url: str,
        path: str,
        timeout_seconds: float,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.provider_name = provider_name
        self.path = path if path.startswith("/") else f"/{path}"
        self.client = httpx.Client(
            base_url=base_url.rstrip("/"),
            timeout=timeout_seconds,
            transport=transport,
        )

    def post_json(
        self,
        *,
        headers: dict[str, str],
        payload: dict[str, Any],
        query_params: dict[str, str] | None = None,
        path: str | None = None,
    ) -> dict[str, Any]:
        try:
            target_path = path if path is not None else self.path
            response = self.client.post(target_path, headers=headers, json=payload, params=query_params)
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise ProviderExecutionError(
                f"{self.provider_name} returned HTTP {exc.response.status_code}.",
                details={"provider": self.provider_name, "status_code": exc.response.status_code},
            ) from exc
        except httpx.HTTPError as exc:
            raise ProviderExecutionError(
                f"{self.provider_name} request failed.",
                details={"provider": self.provider_name, "error": str(exc)},
            ) from exc

        try:
            data = response.json()
        except json.JSONDecodeError as exc:
            raise ProviderExecutionError(
                f"{self.provider_name} returned invalid JSON.",
                details={"provider": self.provider_name},
            ) from exc

        if not isinstance(data, dict):
            raise ProviderExecutionError(
                f"{self.provider_name} returned an unexpected response shape.",
                details={"provider": self.provider_name},
            )

        return data


class OpenAICompatibleLLMProvider(LLMProvider):
    def __init__(
        self,
        *,
        name: str,
        base_url: str,
        path: str,
        api_key: str | None,
        model: str,
        timeout_seconds: float,
        extra_headers: dict[str, str] | None = None,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.name = name
        self.model = model
        self.api_key = api_key
        self.extra_headers = extra_headers or {}
        self.http = _JSONHTTPClient(
            provider_name=name,
            base_url=base_url,
            path=path,
            timeout_seconds=timeout_seconds,
            transport=transport,
        )

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json", **self.extra_headers}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def _response_format(self, request: LLMRequest) -> dict[str, Any] | None:
        if request.response_format == "text":
            return None
        if request.json_schema:
            return {
                "type": "json_schema",
                "json_schema": {
                    "name": request.schema_name or "structured_response",
                    "schema": request.json_schema,
                    "strict": True,
                },
            }
        return {"type": "json_object"}

    def generate(self, request: LLMRequest) -> LLMResponse:
        payload: dict[str, Any] = {
            "model": request.model or self.model,
            "messages": [message.model_dump() for message in request.messages],
            "temperature": request.temperature,
        }
        if request.max_tokens is not None:
            payload["max_tokens"] = request.max_tokens

        response_format = self._response_format(request)
        if response_format is not None:
            payload["response_format"] = response_format

        data = self.http.post_json(headers=self._headers(), payload=payload)

        choices = data.get("choices")
        first_choice = choices[0] if isinstance(choices, list) and choices else {}
        message = first_choice.get("message") if isinstance(first_choice, dict) else {}
        content = _content_to_text(message.get("content") if isinstance(message, dict) else "")

        usage_payload = data.get("usage")
        usage = None
        if isinstance(usage_payload, dict):
            usage = TokenUsage(
                input_tokens=usage_payload.get("prompt_tokens"),
                output_tokens=usage_payload.get("completion_tokens"),
                total_tokens=usage_payload.get("total_tokens"),
            )

        structured_content = None
        if request.response_format != "text":
            structured_content = _extract_json_object(content)

        return LLMResponse(
            provider=self.name,
            model=str(data.get("model") or payload["model"]),
            content=content,
            structured_content=structured_content,
            finish_reason=first_choice.get("finish_reason") if isinstance(first_choice, dict) else None,
            usage=usage,
            raw=data,
        )


class AnthropicLLMProvider(LLMProvider):
    def __init__(
        self,
        *,
        base_url: str,
        path: str,
        api_key: str,
        model: str,
        timeout_seconds: float,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.name = "anthropic"
        self.model = model
        self.api_key = api_key
        self.http = _JSONHTTPClient(
            provider_name=self.name,
            base_url=base_url,
            path=path,
            timeout_seconds=timeout_seconds,
            transport=transport,
        )

    def _headers(self) -> dict[str, str]:
        return {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
        }

    def _convert_messages(self, messages: list[LLMMessage]) -> tuple[str | None, list[dict[str, str]]]:
        system_messages = [message.content for message in messages if message.role == "system"]
        non_system_messages = [
            {
                "role": "assistant" if message.role == "assistant" else "user",
                "content": message.content,
            }
            for message in messages
            if message.role != "system"
        ]

        system_prompt = "\n\n".join(system_messages) if system_messages else None
        return system_prompt, non_system_messages

    def generate(self, request: LLMRequest) -> LLMResponse:
        system_prompt, converted_messages = self._convert_messages(request.messages)

        payload: dict[str, Any] = {
            "model": request.model or self.model,
            "messages": converted_messages,
            "temperature": request.temperature,
            "max_tokens": request.max_tokens or 1024,
        }
        if system_prompt:
            payload["system"] = system_prompt

        data = self.http.post_json(headers=self._headers(), payload=payload)

        content_list = data.get("content")
        content = _content_to_text(content_list)

        usage_payload = data.get("usage")
        usage = None
        if isinstance(usage_payload, dict):
            usage = TokenUsage(
                input_tokens=usage_payload.get("input_tokens"),
                output_tokens=usage_payload.get("output_tokens"),
                total_tokens=(usage_payload.get("input_tokens") or 0)
                + (usage_payload.get("output_tokens") or 0),
            )

        structured_content = None
        if request.response_format != "text":
            structured_content = _extract_json_object(content)

        return LLMResponse(
            provider=self.name,
            model=str(data.get("model") or payload["model"]),
            content=content,
            structured_content=structured_content,
            finish_reason=data.get("stop_reason"),
            usage=usage,
            raw=data,
        )


class GeminiLLMProvider(LLMProvider):
    def __init__(
        self,
        *,
        base_url: str,
        path: str,
        api_key: str,
        model: str,
        timeout_seconds: float,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.name = "google"
        self.model = model
        self.api_key = api_key
        self.path_template = path
        self.http = _JSONHTTPClient(
            provider_name=self.name,
            base_url=base_url,
            path=self._build_path(model),
            timeout_seconds=timeout_seconds,
            transport=transport,
        )

    def _build_path(self, model: str) -> str:
        template = self.path_template or "/v1beta/models/{model}:generateContent"
        if "{model}" in template:
            return template.format(model=model)
        return template

    def _headers(self) -> dict[str, str]:
        return {"Content-Type": "application/json"}

    def _convert_messages(self, messages: list[LLMMessage]) -> tuple[str | None, list[dict[str, Any]]]:
        system_messages = [message.content for message in messages if message.role == "system"]
        non_system_messages = []

        for message in messages:
            if message.role == "system":
                continue
            role = "model" if message.role == "assistant" else "user"
            non_system_messages.append(
                {
                    "role": role,
                    "parts": [{"text": message.content}],
                }
            )

        system_prompt = "\n\n".join(system_messages) if system_messages else None
        return system_prompt, non_system_messages

    def generate(self, request: LLMRequest) -> LLMResponse:
        model = request.model or self.model
        system_prompt, contents = self._convert_messages(request.messages)

        payload: dict[str, Any] = {
            "contents": contents,
            "generationConfig": {
                "temperature": request.temperature,
            },
        }
        if request.max_tokens is not None:
            payload["generationConfig"]["maxOutputTokens"] = request.max_tokens
        if system_prompt:
            payload["system_instruction"] = {
                "parts": [{"text": system_prompt}],
            }
        if request.response_format != "text":
            payload["generationConfig"]["responseMimeType"] = "application/json"

        data = self.http.post_json(
            headers=self._headers(),
            payload=payload,
            query_params={"key": self.api_key},
            path=self._build_path(model),
        )

        candidates = data.get("candidates")
        first_candidate = candidates[0] if isinstance(candidates, list) and candidates else {}
        candidate_content = first_candidate.get("content") if isinstance(first_candidate, dict) else {}
        content = _content_to_text(candidate_content.get("parts") if isinstance(candidate_content, dict) else "")

        usage_payload = data.get("usageMetadata")
        usage = None
        if isinstance(usage_payload, dict):
            usage = TokenUsage(
                input_tokens=usage_payload.get("promptTokenCount"),
                output_tokens=usage_payload.get("candidatesTokenCount"),
                total_tokens=usage_payload.get("totalTokenCount"),
            )

        structured_content = None
        if request.response_format != "text":
            structured_content = _extract_json_object(content)

        return LLMResponse(
            provider=self.name,
            model=str(data.get("modelVersion") or model),
            content=content,
            structured_content=structured_content,
            finish_reason=first_candidate.get("finishReason") if isinstance(first_candidate, dict) else None,
            usage=usage,
            raw=data,
        )
