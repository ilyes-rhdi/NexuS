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
  - response: counts, recent conversations, recent notes, available simulation cases

### Chat

- `GET /v1/conversations`
- `POST /v1/conversations`
- `GET /v1/conversations/:id/messages`
- `POST /v1/conversations/:id/messages`
  - request includes `agentId`, `content`, and optional `mode`
- `GET /v1/conversations/:id/stream?messageId=...`
  - SSE endpoint for streamed assistant output

### Documents and notes

- `GET /v1/documents`
- `GET /v1/documents/:id`
- `GET /v1/notes`
- `POST /v1/notes`
- `PATCH /v1/notes/:id`
- `POST /v1/notes/:id/transform`
  - request: `{ "operation": "summary" | "rewrite" | "simplify" | "study_notes" | "audio_ready" }`

### Simulation

- `GET /v1/simulation/cases`
- `POST /v1/simulation/sessions`
  - request: `{ "caseId": string }`
- `GET /v1/simulation/sessions/:id`
- `POST /v1/simulation/sessions/:id/turns`
  - request: `{ "content": string, "inputMode": "text" | "voice" }`
- `POST /v1/simulation/sessions/:id/finalize`
  - response includes evaluation payload

## Go API -> FastAPI AI service

All AI service APIs live under `/ai/v1`.

### Chat generation

- `POST /ai/v1/chat/respond`
  - request:
    - conversation metadata
    - recent message history
    - selected agent
    - optional streaming flag
  - response:
    - non-streaming JSON result for tests and fallback
    - streamed chunk protocol for live chat

### Document transforms

- `POST /ai/v1/transforms/summarize`
- `POST /ai/v1/transforms/rewrite`
- `POST /ai/v1/transforms/simplify`
- `POST /ai/v1/transforms/study-notes`
- `POST /ai/v1/transforms/audio-ready`

Shared request shape:

- source type: document or note
- input text
- optional title and context
- optional user instructions

### Simulation

- `POST /ai/v1/simulation/patient-turn`
  - request:
    - case definition
    - session transcript
    - latest student message
  - response:
    - patient reply
    - hidden case state delta if needed
- `POST /ai/v1/simulation/evaluate`
  - request:
    - case definition
    - full transcript
  - response:
    - strengths
    - missed questions
    - reasoning feedback
    - safety concerns
    - improvement suggestions
    - score breakdown

### Voice

- `POST /ai/v1/voice/stt`
- `POST /ai/v1/voice/tts`

The MVP will expose clear interfaces even if provider implementations are mocked.

## Correlation and errors

- Go sends `X-Request-ID` to FastAPI on every AI workflow call.
- FastAPI returns structured errors:
  - `code`
  - `message`
  - `details`
- Go normalizes browser-facing errors to a consistent envelope.

