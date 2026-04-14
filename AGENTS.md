# AGENTS.md

This repository contains the MVP for an educational web platform focused on clinical reasoning practice with multiple AI agents. Future work should stay aligned with the constraints below.

## Product framing

- This is a medical education product, not a diagnostic tool for real patients.
- UI copy, prompts, API responses, and demo data must reinforce the educational scope.
- Avoid language that implies clinical decision support for live patient care.

## Architecture guardrails

- `apps/web` is the only frontend and must call only `apps/api`.
- `apps/api` is the main backend and gateway. It owns auth, authorization, persistence, uploads, metadata, and streaming to the browser.
- `apps/ai-service` owns AI orchestration only: agent routing, prompt assembly, simulation logic, note transforms, document transforms, and voice adapters.
- Keep Go-to-FastAPI communication explicit through documented HTTP JSON contracts. Do not create hidden RPC-style coupling.
- Prefer SSE from the Go backend to the browser for streaming. The browser should not connect directly to the AI service.

## Delivery style

- Build in pragmatic vertical slices.
- Prefer a small working end-to-end flow over broad but hollow scaffolding.
- Commit in small logical units with clear messages.
- Keep stubs explicit. If a provider or workflow is mocked, label it in code and docs.

## Coding guidelines

- Prefer readability over cleverness.
- Keep files and functions reasonably small.
- Add comments only where they help explain intent or a non-obvious constraint.
- Add tests for core business logic and critical handlers.
- Update docs when architecture or API contracts change.

## Domain boundaries

- Go backend persists:
  - users
  - conversations and messages
  - documents and notes
  - simulation sessions and evaluations
- FastAPI persists nothing durable in the MVP unless there is a clear temporary cache need.
- Prompt content and clinical case definitions belong in documented assets, not inlined across many files.

## Safety and clinical simulation

- Patient agents should disclose information progressively based on the student’s questions.
- Coach agents should evaluate reasoning quality, missed red flags, and communication, not only the final diagnosis.
- Demo cases must be clearly synthetic and educational.

## Documentation obligations

- Keep `README.md` current with all important technical choices.
- Keep `docs/architecture.md` current with service responsibilities and data flow.
- Keep `docs/api-contracts.md` current with HTTP boundaries and payload shapes.
- Keep `docs/prompts.md` current with prompt design rules and case structure.

