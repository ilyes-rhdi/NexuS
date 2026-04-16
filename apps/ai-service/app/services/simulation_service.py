from __future__ import annotations

from app.models.schemas import (
    EvaluationRequest,
    EvaluationResponse,
    PatientTurnRequest,
    PatientTurnResponse,
)
from app.runtime.service import AgentRuntime


class SimulationService:
    def __init__(self, runtime: AgentRuntime) -> None:
        self.runtime = runtime

    def patient_turn(self, request: PatientTurnRequest) -> PatientTurnResponse:
        return self.runtime.patient_turn(request)

    def evaluate(self, request: EvaluationRequest) -> EvaluationResponse:
        return self.runtime.evaluate(request)
