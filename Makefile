SHELL := /bin/sh

.PHONY: up down logs seed fmt lint test web-install web-dev api-dev ai-dev

up:
	docker compose up --build -d

down:
	docker compose down

logs:
	docker compose logs -f --tail=200

seed:
	docker compose exec api ./api seed

fmt:
	cd apps/web && npm run format
	cd apps/api && gofmt -w ./...
	cd apps/ai-service && python -m ruff format .

lint:
	cd apps/web && npm run lint
	cd apps/api && go test ./...
	cd apps/ai-service && python -m ruff check .

test:
	cd apps/api && go test ./...
	cd apps/ai-service && python -m pytest

web-install:
	cd apps/web && npm install

web-dev:
	cd apps/web && npm run dev

api-dev:
	cd apps/api && go run ./cmd/api

ai-dev:
	cd apps/ai-service && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

