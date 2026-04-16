from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class AgentId(str, Enum):
    ORCHESTRATOR = "orchestrator"
    LIBRARIAN = "librarian"
    NOTES = "notes"
    PATIENT_SIMULATOR = "patient-simulator"
    CLINICAL_COACH = "clinical-coach"


class MessageRole(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    STUDENT = "student"
    PATIENT = "patient"
    COACH = "coach"


class SessionKind(str, Enum):
    GENERIC = "generic"
    CHAT = "chat"
    SIMULATION = "simulation"
    TRANSFORM = "transform"
    VOICE = "voice"


class InputType(str, Enum):
    TEXT = "text"
    MESSAGES = "messages"
    AUDIO = "audio"
    DOCUMENT = "document"
    NOTE = "note"
    CASE_DEFINITION = "case_definition"
    TRANSCRIPT = "transcript"


class OutputType(str, Enum):
    TEXT = "text"
    ROUTING = "routing"
    STRUCTURED = "structured"
    PATIENT_REPLY = "patient_reply"
    COACH_EVALUATION = "coach_evaluation"
    TRANSFORM = "transform"
    AUDIO = "audio"


class ResponseModality(str, Enum):
    TEXT = "text"
    AUDIO = "audio"


class ChatMessage(BaseModel):
    role: MessageRole
    content: str
    timestamp: str | None = None


class AudioInput(BaseModel):
    audio_base64: str
    mime_type: str = "audio/wav"
    filename: str | None = None
    language: str | None = None


class VoiceOutputOptions(BaseModel):
    voice: str | None = None
    audio_format: str | None = None
    include_audio: bool = True


class SessionContext(BaseModel):
    session_id: str | None = None
    kind: SessionKind = SessionKind.GENERIC
    agent_id: AgentId | None = None
    history: list[ChatMessage] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    started_at: str | None = None
    updated_at: str | None = None


class RoutingDecision(BaseModel):
    requested_agent_id: AgentId | None = None
    resolved_agent_id: AgentId
    auto_routed: bool = False
    reason: str
    confidence: float = 1.0


class ProviderTrace(BaseModel):
    llm_provider: str
    llm_model: str | None = None
    stt_provider: str | None = None
    tts_provider: str | None = None
    fallback_used: bool = False
    details: dict[str, Any] = Field(default_factory=dict)


class AgentDescriptor(BaseModel):
    id: AgentId
    name: str
    role: str
    system_prompt: str
    allowed_input_types: list[InputType]
    allowed_output_types: list[OutputType]
    capabilities: list[str]
    response_schema: str
    memory_policy: str


class ListAgentsResponse(BaseModel):
    agents: list[AgentDescriptor]


class CoachEvaluationPayload(BaseModel):
    strengths: list[str] = Field(default_factory=list)
    missing_questions: list[str] = Field(default_factory=list)
    reasoning_feedback: str
    safety_concerns: list[str] = Field(default_factory=list)
    suggested_improvement: str
    suggested_next_steps: list[str] = Field(default_factory=list)
    overall_score: int
    criteria: dict[str, int] = Field(default_factory=dict)
    content: str


class PatientReplyPayload(BaseModel):
    content: str
    revealed_topics: list[str] = Field(default_factory=list)
    remaining_topics: list[str] = Field(default_factory=list)
    persona_name: str | None = None
    demeanor: str | None = None


class StudyPayload(BaseModel):
    summary: str
    simplified_explanation: str
    study_bullets: list[str] = Field(default_factory=list)
    content: str


class TransformVersionMetadata(BaseModel):
    operation: str
    source_type: str
    source_title: str | None = None
    source_word_count: int = 0
    created_at: str
    agent_id: AgentId
    instructions_applied: str | None = None


class TransformPayload(BaseModel):
    summary: str | None = None
    simplified_explanation: str | None = None
    rewritten_text: str | None = None
    study_bullets: list[str] = Field(default_factory=list)
    transformed_text: str | None = None
    audio_script: str | None = None
    content: str
    version_metadata: TransformVersionMetadata


class GenericAgentPayload(BaseModel):
    content: str
    sections: dict[str, str] = Field(default_factory=dict)
    bullets: list[str] = Field(default_factory=list)


class ChatRequest(BaseModel):
    conversation_id: str | None = None
    agent_id: AgentId = AgentId.ORCHESTRATOR
    messages: list[ChatMessage] = Field(default_factory=list)
    stream: bool = False
    context: dict[str, Any] = Field(default_factory=dict)
    auto_route: bool = False
    session: SessionContext | None = None
    response_modalities: list[ResponseModality] = Field(default_factory=lambda: [ResponseModality.TEXT])
    audio_input: AudioInput | None = None
    voice: VoiceOutputOptions | None = None


class ChatResponse(BaseModel):
    agent_id: AgentId
    content: str
    mode: str = "operational"
    disclaimers: list[str] = Field(default_factory=list)
    routing: RoutingDecision | None = None
    provider: ProviderTrace | None = None
    session: SessionContext | None = None
    structured_response: dict[str, Any] = Field(default_factory=dict)
    audio: TextToSpeechResponse | None = None


class TransformRequest(BaseModel):
    source_type: str = "text"
    title: str | None = None
    text: str
    instructions: str | None = None
    session: SessionContext | None = None
    context: dict[str, Any] = Field(default_factory=dict)


class TransformResponse(BaseModel):
    operation: str
    content: str
    mode: str = "operational"
    agent_id: AgentId
    result: TransformPayload
    provider: ProviderTrace | None = None
    session: SessionContext | None = None
    disclaimers: list[str] = Field(default_factory=list)


class SimulationEvent(BaseModel):
    role: MessageRole
    content: str
    input_mode: str = "text"


class PatientTurnRequest(BaseModel):
    case_definition: dict[str, Any]
    transcript: list[SimulationEvent] = Field(default_factory=list)
    latest_student_message: str
    session: SessionContext | None = None
    response_modalities: list[ResponseModality] = Field(default_factory=lambda: [ResponseModality.TEXT])
    voice: VoiceOutputOptions | None = None


class PatientTurnResponse(BaseModel):
    content: str
    revealed_topics: list[str] = Field(default_factory=list)
    remaining_topics: list[str] = Field(default_factory=list)
    persona_name: str | None = None
    mode: str = "operational"
    provider: ProviderTrace | None = None
    session: SessionContext | None = None
    audio: TextToSpeechResponse | None = None


class EvaluationRequest(BaseModel):
    case_definition: dict[str, Any]
    transcript: list[SimulationEvent] = Field(default_factory=list)
    session: SessionContext | None = None


class EvaluationResponse(BaseModel):
    strengths: list[str]
    missing_questions: list[str]
    reasoning_feedback: str
    safety_concerns: list[str]
    suggested_improvement: str
    overall_score: int
    criteria: dict[str, int]
    content: str
    suggested_next_steps: list[str] = Field(default_factory=list)
    mode: str = "operational"
    provider: ProviderTrace | None = None
    session: SessionContext | None = None


class SpeechToTextRequest(BaseModel):
    audio_base64: str | None = None
    mime_type: str | None = None
    language: str | None = None
    mock_transcript: str | None = None
    session: SessionContext | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class SpeechToTextResponse(BaseModel):
    transcript: str
    provider: str
    mode: str = "operational"
    language: str | None = None
    duration_ms: int | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    session: SessionContext | None = None


class TextToSpeechRequest(BaseModel):
    text: str
    voice: str | None = None
    audio_format: str | None = None
    sample_rate_hz: int | None = None
    session: SessionContext | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class TextToSpeechResponse(BaseModel):
    audio_text: str
    provider: str
    mode: str = "operational"
    voice: str | None = None
    audio_format: str | None = None
    audio_base64: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    session: SessionContext | None = None


class AgentExecutionRequest(BaseModel):
    agent_id: AgentId | None = None
    input_text: str | None = None
    messages: list[ChatMessage] = Field(default_factory=list)
    context: dict[str, Any] = Field(default_factory=dict)
    auto_route: bool = False
    session: SessionContext | None = None
    audio_input: AudioInput | None = None
    response_modalities: list[ResponseModality] = Field(default_factory=lambda: [ResponseModality.TEXT])
    voice: VoiceOutputOptions | None = None


class AgentExecutionResponse(BaseModel):
    agent_id: AgentId
    agent_name: str
    content: str
    disclaimers: list[str] = Field(default_factory=list)
    routing: RoutingDecision | None = None
    session: SessionContext | None = None
    provider: ProviderTrace | None = None
    structured_response: dict[str, Any] = Field(default_factory=dict)
    audio: TextToSpeechResponse | None = None
