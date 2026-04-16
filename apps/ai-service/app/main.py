from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes import build_router
from app.core.config import get_settings
from app.core.errors import AIServiceError
from app.providers.factory import build_provider_bundle
from app.runtime.service import build_agent_runtime


def create_app() -> FastAPI:
    settings = get_settings()
    providers = build_provider_bundle(settings)
    runtime = build_agent_runtime(settings, providers)

    app = FastAPI(
        title=f"{settings.app_name} AI Service",
        version="0.2.0",
        description=(
            "Operational multi-agent runtime for The Clinical Atelier. The service owns provider-backed "
            "agent orchestration, study transforms, simulation logic, and voice adapters."
        ),
    )

    @app.exception_handler(AIServiceError)
    def handle_ai_service_error(_: Request, exc: AIServiceError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "details": exc.details,
                }
            },
        )

    app.include_router(build_router(runtime))
    return app


app = create_app()
