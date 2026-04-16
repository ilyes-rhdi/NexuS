from __future__ import annotations

from fastapi import APIRouter

from app.models.schemas import (
    AgentExecutionRequest,
    AgentExecutionResponse,
    ChatRequest,
    ChatResponse,
    EvaluationRequest,
    EvaluationResponse,
    ListAgentsResponse,
    PatientTurnRequest,
    PatientTurnResponse,
    SpeechToTextRequest,
    SpeechToTextResponse,
    TextToSpeechRequest,
    TextToSpeechResponse,
    TransformRequest,
    TransformResponse,
)
from app.runtime.service import AgentRuntime
from app.services.agent_service import AgentService
from app.services.chat_service import ChatService
from app.services.simulation_service import SimulationService
from app.services.transform_service import TransformService
from app.services.voice_service import VoiceService


def build_router(runtime: AgentRuntime) -> APIRouter:
    router = APIRouter()
    agent_service = AgentService(runtime)
    chat_service = ChatService(runtime)
    transform_service = TransformService(runtime)
    simulation_service = SimulationService(runtime)
    voice_service = VoiceService(runtime)

    @router.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @router.get("/ai/v1/agents", response_model=ListAgentsResponse)
    def list_agents() -> ListAgentsResponse:
        return agent_service.list_agents()

    @router.post("/ai/v1/agents/execute", response_model=AgentExecutionResponse)
    def execute_agent(request: AgentExecutionRequest) -> AgentExecutionResponse:
        return agent_service.execute(request)

    @router.post("/ai/v1/orchestrate", response_model=AgentExecutionResponse)
    def orchestrate(request: AgentExecutionRequest) -> AgentExecutionResponse:
        request.auto_route = True
        return agent_service.execute(request)

    @router.post("/ai/v1/chat/respond", response_model=ChatResponse)
    def chat_respond(request: ChatRequest) -> ChatResponse:
        return chat_service.respond(request)

    @router.post("/ai/v1/transforms/summarize", response_model=TransformResponse)
    def summarize(request: TransformRequest) -> TransformResponse:
        return transform_service.summarize(request)

    @router.post("/ai/v1/transforms/rewrite", response_model=TransformResponse)
    def rewrite(request: TransformRequest) -> TransformResponse:
        return transform_service.rewrite(request)

    @router.post("/ai/v1/transforms/simplify", response_model=TransformResponse)
    def simplify(request: TransformRequest) -> TransformResponse:
        return transform_service.simplify(request)

    @router.post("/ai/v1/transforms/study-notes", response_model=TransformResponse)
    def study_notes(request: TransformRequest) -> TransformResponse:
        return transform_service.study_notes(request)

    @router.post("/ai/v1/transforms/audio-ready", response_model=TransformResponse)
    def audio_ready(request: TransformRequest) -> TransformResponse:
        return transform_service.audio_ready(request)

    @router.post("/ai/v1/simulation/patient-turn", response_model=PatientTurnResponse)
    def patient_turn(request: PatientTurnRequest) -> PatientTurnResponse:
        return simulation_service.patient_turn(request)

    @router.post("/ai/v1/simulation/evaluate", response_model=EvaluationResponse)
    def evaluate(request: EvaluationRequest) -> EvaluationResponse:
        return simulation_service.evaluate(request)

    @router.post("/ai/v1/voice/stt", response_model=SpeechToTextResponse)
    def speech_to_text(request: SpeechToTextRequest) -> SpeechToTextResponse:
        return voice_service.speech_to_text(request)

    @router.post("/ai/v1/voice/tts", response_model=TextToSpeechResponse)
    def text_to_speech(request: TextToSpeechRequest) -> TextToSpeechResponse:
        return voice_service.text_to_speech(request)

    return router
