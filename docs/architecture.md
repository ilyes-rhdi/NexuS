# Architecture

## System context

The Clinical Atelier is split into three runtime components plus its data layer:

- Next.js web frontend
- Go application backend
- FastAPI AI service
- PostgreSQL and Redis

```text
Browser
  |
  v
Next.js web (UI only)
  |
  v
Go API gateway / app backend
  | \
  |  \-> PostgreSQL
  |  \-> Redis
  v
FastAPI AI service
```

Internal module paths still use `nexus` in a few places. That is an implementation detail, not the product name.

## Why this split

- The Go service keeps app rules, persistence, auth, and browser-facing APIs in one place.
- The FastAPI service isolates prompt engineering and AI workflow logic, making prompt-heavy iteration faster without polluting the core backend.
- The frontend stays intentionally thin and avoids service choreography.

## Service responsibilities

### Web

- Route rendering and UI state
- Auth session handling through Go API cookies
- Chat, library, notes, and simulation user interfaces
- Browser audio capture and playback hooks for the local voice workflow used in MVP demos

### Go API

- Auth and authorization
- User/session lifecycle
- CRUD for conversations, messages, documents, notes, and simulation sessions
- Demo seed endpoints and dashboard summaries
- Validation, policy enforcement, and API composition
- SSE streaming to the browser
- HTTP client for the AI service

### AI service

- Agent selection and orchestration
- Agent registry and runtime execution
- Prompt templates and workflow assembly
- Document transforms: summarize, rewrite, simplify, study notes
- Simulation turn engine for the patient agent
- Final evaluation by the coach agent
- Voice adapter abstraction for speech-to-text and text-to-speech
- Provider adapters for:
  - LLM
  - STT
  - TTS

Default runtime behavior for local development:

- LLM provider selection can be configured with `AI_PROVIDER`, `AI_API_KEY`, and optional `AI_MODEL`.
- STT defaults to a local open-source adapter.
- TTS defaults to a local open-source adapter.
- Provider-specific base URLs and paths remain available as optional advanced overrides.

## AI runtime layers

Within `apps/ai-service`, the runtime is split into these internal layers:

- `app/providers`: provider interfaces plus concrete adapters and fallback wiring
- `app/runtime`: agent definitions, registry, routing logic, and session-aware execution
- `app/services`: thin application-facing facades for chat, transforms, simulation, and voice
- `app/api`: FastAPI routes that expose stable HTTP JSON contracts to the Go backend

The current runtime is provider-agnostic at the application layer. Provider-specific request formatting is isolated inside the adapter layer.

## Streaming approach

- Browser opens SSE connection to the Go API.
- Go API starts an AI workflow request against FastAPI.
- FastAPI currently returns non-streaming JSON responses for the runtime layer.
- Go API relays chat output to the browser as SSE events and persists the final assistant message.

This keeps browser credentials and orchestration control in the main backend.

## Persistence model

Durable entities live in PostgreSQL:

- users
- conversations
- messages
- documents
- notes
- note_versions
- simulation_cases
- simulation_sessions
- simulation_events
- evaluations

Redis is reserved for:

- transient streaming state
- optional pub/sub
- future background workflow support

## Security notes

- JWT auth will be issued by Go and stored in HTTP-only cookies for the MVP.
- CORS will be restricted to the web origin in local development.
- Uploaded or demo documents are metadata-managed by Go; AI service receives only the text/content needed for a workflow.

## Extensibility notes

- AI provider adapters should sit behind small interfaces.
- Clinical cases should be data-driven rather than hard-coded in controller logic.
- API contracts must be versionable and documented before adding new workflow types.
