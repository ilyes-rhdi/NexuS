# The Clinical Atelier

The Clinical Atelier is an MVP monorepo for a medical education platform centered on clinical reasoning practice with multiple AI agents. It lets a learner sign in, chat with study-oriented agents, browse demo learning resources, turn content into notes, and run virtual patient simulations with structured coaching feedback.

The product is educational only. It is not a diagnostic tool for real patient care.

Some internal module, package, and infrastructure identifiers still use `nexus` to avoid unnecessary churn in the current MVP. User-facing branding should read as The Clinical Atelier.

## Core technical choices

- Monorepo: keeps the web app, Go backend, AI service, docs, and infrastructure aligned in one place.
- Next.js App Router + TypeScript: fast MVP iteration with a production-friendly frontend structure.
- Go backend as the primary API gateway: centralizes auth, persistence, authorization, SSE streaming, and app-level business APIs.
- FastAPI AI service: isolates LLM orchestration, prompt workflows, simulation logic, note transforms, and voice adapters from core app concerns.
- PostgreSQL: durable relational store for users, chats, notes, documents, simulation sessions, and evaluations.
- Redis: optional cache/pub-sub layer for streaming support, transient coordination, and future background workflows.
- HTTP JSON contracts between Go and FastAPI: explicit, debuggable, easy to version, and simple to document.
- SSE from Go to web: simpler MVP streaming story than browser WebSockets for one-way assistant responses.
- Built-in AI provider adapters behind explicit contracts: the MVP runs locally with a simple provider setup while preserving clear extension points.

## MVP scope

- Demo login and authenticated workspace
- Dashboard with quick stats and recent activity
- Centralized multi-agent chat with streamed assistant responses
- Library page with demo resources
- Notes workspace with generated summaries, rewrites, simplified text, and study notes
- Clinical simulation page with:
  - patient simulator agent
  - silent coach/evaluator agent
  - stored session history and evaluation
- Voice workflow abstractions with placeholder adapters for speech-to-text and text-to-speech

## Architecture summary

- `apps/web`: Next.js frontend. Calls only the Go backend.
- `apps/api`: Go backend. Owns auth, persistence, authorization, uploads, and browser-facing APIs.
- `apps/ai-service`: FastAPI service. Owns AI orchestration and clinical reasoning workflows.
- `docs/`: architecture, contracts, prompts, and scope notes.
- `packages/shared-types`: TypeScript types shared by the frontend.

More detail lives in [docs/architecture.md](docs/architecture.md) and [docs/api-contracts.md](docs/api-contracts.md).

## AI runtime

The FastAPI service now uses a provider-backed multi-agent runtime:

- First-class LLM provider adapters built into the repository (`openai`, `anthropic`, `groq`, `openrouter`, `ollama`, plus `mock` and `http`)
  - Includes first-class Google Gemini Developer API support (`google` / `gemini`) with a free-tier-safe default model (`gemini-2.5-flash`)
- Local default voice adapters (`local` STT and `local` TTS) using open-source Python tooling, plus `mock` and `http` fallbacks
- An agent registry for:
  - orchestrator
  - clinical coach
  - patient simulator
  - librarian
  - notes assistant
- A routing layer that supports direct agent execution and automatic routing
- Structured response models for chat, transforms, patient turns, coach evaluations, and voice results
- Voice flows for:
  - audio input -> transcription -> agent response
  - text input -> agent response -> audio packaging

Current AI runtime endpoints remain compatible with the existing Go backend while exposing richer structured metadata and new generic execution endpoints for future backend integration.

## Local development

The target local setup is Docker Compose plus service-local dev commands.

1. Copy `.env.example` to `.env`.
2. Start dependencies or the whole stack with `make up`.
3. Run `make seed` after the services are healthy.
4. Sign in with the demo credentials from `.env.example`.

Important AI runtime env vars:

- Common setup:
  - `AI_PROVIDER`: `google` (or `gemini`), `mock`, `openai`, `anthropic`, `groq`, `openrouter`, `ollama`, or `http`
  - `AI_API_KEY` (required for cloud providers)
  - `AI_MODEL` (optional)
- Optional advanced overrides:
  - `AI_LLM_PROVIDER`
  - `AI_LLM_BASE_URL`
  - `AI_LLM_API_KEY`
  - `AI_LLM_MODEL`
  - `AI_LLM_CHAT_PATH`
- `AI_PROVIDER_FALLBACK`: `mock` or `error`
- `AI_STT_PROVIDER`: defaults to `local` (can be `mock` or `http`)
- `AI_STT_BASE_URL` (only needed when `AI_STT_PROVIDER=http`)
- `AI_TTS_PROVIDER`: defaults to `local` (can be `mock` or `http`)
- `AI_TTS_BASE_URL` (only needed when `AI_TTS_PROVIDER=http`)
- `AI_TTS_DEFAULT_VOICE`

Planned default ports:

- Web: `3000`
- Go API: `8080`
- AI service: `8000`
- PostgreSQL: `5432`
- Redis: `6379`

## Repository layout

```text
/
|- AGENTS.md
|- README.md
|- .env.example
|- docker-compose.yml
|- Makefile
|- apps/
|  |- web/
|  |- api/
|  `- ai-service/
|- packages/
|  |- shared-types/
|  `- shared-config/
|- docs/
|- infra/
`- scripts/
```

## Verification

- `npm run lint`
- `npm run build -w @nexus/web`
- `go test ./...` from `apps/api`
- `python -m pytest` from `apps/ai-service`

## Milestone plan

1. Foundations: docs, architecture rules, scaffold, Docker Compose, env examples.
2. Backend base: Go API foundation, FastAPI foundation, database, auth, health.
3. Chat slice: conversations, messages, orchestration, streaming, chat UI.
4. Library and notes slice: demo resources, note CRUD, AI transforms, UI.
5. Simulation slice: demo cases, patient turns, coach evaluation, UI.
6. Voice and polish: provider abstractions, tests, observability, docs.
