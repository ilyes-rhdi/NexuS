from __future__ import annotations
from fastapi import status


class AIServiceError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        *,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: dict | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or {}






class ProviderConfigError(AIServiceError):
    def __init__(self, message: str, *, details: dict | None = None) -> None:
        super().__init__(
            "provider_config_error",
            message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=details,
        )


class ProviderExecutionError(AIServiceError):
    def __init__(self, message: str, *, details: dict | None = None) -> None:
        super().__init__(
            "provider_execution_error",
            message,
            status_code=status.HTTP_502_BAD_GATEWAY,
            details=details,
        )


class AgentResolutionError(AIServiceError):
    def __init__(self, message: str, *, details: dict | None = None) -> None:
        super().__init__(
            "agent_resolution_error",
            message,
            status_code=status.HTTP_404_NOT_FOUND,
            details=details,
        )


class ValidationError(AIServiceError):
    def __init__(self, message: str, *, details: dict | None = None) -> None:
        super().__init__(
            "validation_error",
            message,
            status_code=status.HTTP_400_BAD_REQUEST,
            details=details,
        )
