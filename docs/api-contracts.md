# API Contracts

This document defines the two most important boundaries:

1. Web -> Go API
2. Go API -> FastAPI AI service

## Web -> Go API

All browser-facing APIs live under `/v1`.

### Auth

- `POST /v1/auth/login`
  - request: `{ "email": string, "password": string }`
  - response: `{ "user": UserDTO }`
- `POST /v1/auth/logout`
  - response: `{ "ok": true }`
- `GET /v1/auth/me`
  - response: `{ "user": UserDTO }`

### Dashboard

- `GET /v1/dashboard/summary`
  - response: `DashboardSummary` JSON object with counts, recent conversations, recent notes, and available simulation cases

### Chat

- `GET /v1/agents`
  - response: `{ "agents": AgentDTO[] }`
- `GET /v1/conversations`
  - response: `{ "conversations": ConversationDTO[] }`
- `POST /v1/conversations`
  - request: `{ "title": string, "agentId": string }`
  - response: `{ "conversation": ConversationDTO }`
- `GET /v1/conversations/:id/messages`
  - response: `{ "messages": MessageDTO[] }`
- `POST /v1/conversations/:id/messages`
  - request: `{ "agentId": string, "content": string }`
  - response: `{ "userMessage": MessageDTO, "assistantMessage": MessageDTO }`
- `GET /v1/conversations/:id/stream?assistantMessageId=...`
  - SSE endpoint for streamed assistant output
  - event types: `chunk`, `done`, `error`

### Documents and notes

- `GET /v1/documents`
  - response: `{ "documents": DocumentDTO[] }`
- `GET /v1/documents/:id`
  - response: `{ "document": DocumentDTO }`
- `GET /v1/notes`
  - response: `{ "notes": NoteDTO[] }`
- `POST /v1/notes`
  - request: `{ "title": string, "content": string, "sourceDocumentId"?: string | null }`
  - response: `{ "note": NoteDTO }`
- `PATCH /v1/notes/:id`
  - request: `{ "title": string, "content": string }`
  - response: `{ "note": NoteDTO }`
- `POST /v1/notes/:id/transform`
  - request:
    - `operation`: `"summary" | "rewrite" | "simplify" | "study_notes" | "audio_ready"`
    - `sourceType`: `"document" | "note" | "text"`
    - optional `sourceDocumentId`
    - optional `text`
    - optional `instructions`
  - response: `{ "note": NoteDTO }`

### Simulation

- `GET /v1/simulation/cases`
  - response: `{ "cases": SimulationCaseDTO[] }`
- `POST /v1/simulation/sessions`
  - request: `{ "caseId": string }`
  - response: `{ "session": SimulationSessionDTO }`
- `GET /v1/simulation/sessions/:id`
  - response: `{ "session": SimulationSessionDTO }`
- `POST /v1/simulation/sessions/:id/turns`
  - request: `{ "content": string, "inputMode": "text" | "voice" }`
  - response: `{ "session": SimulationSessionDTO }`
- `POST /v1/simulation/sessions/:id/finalize`
  - response: `{ "evaluation": EvaluationDTO }`

## Go API -> FastAPI AI service

All AI service APIs live under `/ai/v1`.

Go-to-FastAPI calls are plain HTTP JSON. Browser streaming is handled by Go, not by a direct browser connection to FastAPI.

The existing Go integration still relies on these stable endpoints:

- `POST /ai/v1/chat/respond`
- `POST /ai/v1/transforms/*`
- `POST /ai/v1/simulation/patient-turn`
- `POST /ai/v1/simulation/evaluate`
- `POST /ai/v1/voice/stt`
- `POST /ai/v1/voice/tts`

The AI service now also exposes generic runtime endpoints for future backend integration:

- `GET /ai/v1/agents`
- `POST /ai/v1/agents/execute`
- `POST /ai/v1/orchestrate`

### Chat generation

- `POST /ai/v1/chat/respond`
  - request:
    - `conversation_id`
    - `agent_id`
    - `messages`
    - optional `context`
    - `stream`
    - optional `auto_route`
    - optional `session`
    - optional `response_modalities`
  - response:
    - stable top-level fields:
      - `agent_id`
      - `content`
      - `disclaimers`
    - extended fields:
      - `routing`
      - `provider`
      - `session`
      - `structured_response`
      - optional `audio`

### Generic runtime execution

- `GET /ai/v1/agents`
  - response: agent registry metadata including id, role, capabilities, allowed input types, allowed output types, response schema, and memory policy
- `POST /ai/v1/agents/execute`
  - request:
    - optional `agent_id`
    - optional `input_text`
    - optional `messages`
    - optional `audio_input`
    - optional `context`
    - optional `session`
    - optional `auto_route`
    - optional `response_modalities`
    - optional `voice`
  - response:
    - `agent_id`
    - `agent_name`
    - `content`
    - `structured_response`
    - `routing`
    - `provider`
    - `session`
    - optional `audio`
- `POST /ai/v1/orchestrate`
  - same request and response shape as `POST /ai/v1/agents/execute`
  - forces automatic routing

### Document transforms

- `POST /ai/v1/transforms/summarize`
- `POST /ai/v1/transforms/rewrite`
- `POST /ai/v1/transforms/simplify`
- `POST /ai/v1/transforms/study-notes`
- `POST /ai/v1/transforms/audio-ready`

Shared request shape:

- `source_type`
- `text`
- optional `title`
- optional `instructions`
- optional `context`
- optional `session`

Shared transform response shape:

- stable top-level fields:
  - `operation`
  - `content`
- extended fields:
  - `agent_id`
  - `result`
  - `provider`
  - `session`
  - `disclaimers`

### Simulation

- `POST /ai/v1/simulation/patient-turn`
  - request:
    - `case_definition`
    - `transcript`
    - `latest_student_message`
    - optional `session`
    - optional `response_modalities`
    - optional `voice`
  - response:
    - stable top-level fields:
      - `content`
      - `revealed_topics`
    - extended fields:
      - `remaining_topics`
      - `persona_name`
      - `provider`
      - `session`
      - optional `audio`
- `POST /ai/v1/simulation/evaluate`
  - request:
    - `case_definition`
    - `transcript`
    - optional `session`
  - response:
    - strengths
    - missed questions
    - reasoning feedback
    - safety concerns
    - improvement suggestions
    - score breakdown
    - coach summary content
    - suggested next steps
    - provider and session metadata

### Voice

- `POST /ai/v1/voice/stt`
  - request:
    - optional `audio_base64`
    - optional `mime_type`
    - optional `language`
    - optional `mock_transcript`
    - optional `session`
    - optional `metadata`
  - response:
    - `transcript`
    - `provider`
    - `mode`
    - optional `language`
    - optional `duration_ms`
    - `metadata`
- `POST /ai/v1/voice/tts`
  - request:
    - `text`
    - optional `voice`
    - optional `audio_format`
    - optional `sample_rate_hz`
    - optional `session`
    - optional `metadata`
  - response:
    - `audio_text`
    - `provider`
    - `mode`
    - optional `voice`
    - optional `audio_format`
    - optional `audio_base64`
    - `metadata`

The runtime supports:

- audio input -> transcription -> agent response
- text input -> agent response -> audio packaging
- combined text and audio responses through the generic execution endpoint

## Low-level provider contracts

The AI runtime is provider-agnostic above the adapter layer.

Common local setup does not require wiring low-level provider URLs:

- LLM: configure `AI_PROVIDER`, `AI_API_KEY`, and optional `AI_MODEL`.
- STT/TTS: local adapters are enabled by default.

The `http` provider contracts below are only required when integrating a custom external provider endpoint.

### LLM provider contract

- request body:
  - `model`
  - `messages`
  - `response_format`:
    - `type`
    - optional `schema_name`
    - optional `schema`
  - optional `temperature`
  - optional `max_tokens`
  - optional `metadata`
- response body:
  - `content`
  - optional `structured_content`
  - optional `model`
  - optional `finish_reason`
  - optional `usage`

### STT provider contract

- request body:
  - optional `audio_base64`
  - optional `mime_type`
  - optional `language`
  - optional `mock_transcript`
  - optional `metadata`
- response body:
  - `transcript`
  - optional `language`
  - optional `duration_ms`

### TTS provider contract

- request body:
  - `text`
  - optional `voice`
  - optional `audio_format`
  - optional `sample_rate_hz`
  - optional `metadata`
- response body:
  - `audio_text`
  - optional `voice`
  - optional `audio_format`
  - optional `audio_base64`

## Correlation and errors

- Go sends `X-Request-ID` to FastAPI on every AI workflow call.
- FastAPI returns structured errors:
  - `code`
  - `message`
  - `details`
- Go normalizes browser-facing errors to a consistent envelope.
