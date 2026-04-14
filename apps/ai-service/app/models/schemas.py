from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


AgentId = Literal[
    "orchestrator",
    "librarian",
    "notes",
    "patient-simulator",
    "clinical-coach",
]


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant", "student", "patient", "coach"]
    content: str


class ChatRequest(BaseModel):
    conversation_id: str | None = None
    agent_id: AgentId
    messages: list[ChatMessage] = Field(default_factory=list)
    stream: bool = False
    context: dict[str, Any] = Field(default_factory=dict)


class ChatResponse(BaseModel):
    agent_id: AgentId
    content: str
    mode: Literal["mock"] = "mock"
    disclaimers: list[str] = Field(default_factory=list)


class TransformRequest(BaseModel):
    source_type: Literal["document", "note", "text"] = "text"
    title: str | None = None
    text: str
    instructions: str | None = None


class TransformResponse(BaseModel):
    operation: Literal["summary", "rewrite", "simplify", "study_notes", "audio_ready"]
    content: str
    mode: Literal["mock"] = "mock"


class SimulationEvent(BaseModel):
    role: Literal["student", "patient", "coach"]
    content: str
    input_mode: Literal["text", "voice"] = "text"


class PatientTurnRequest(BaseModel):
    case_definition: dict[str, Any]
    transcript: list[SimulationEvent] = Field(default_factory=list)
    latest_student_message: str


class PatientTurnResponse(BaseModel):
    content: str
    revealed_topics: list[str] = Field(default_factory=list)
    mode: Literal["mock"] = "mock"


class EvaluationRequest(BaseModel):
    case_definition: dict[str, Any]
    transcript: list[SimulationEvent] = Field(default_factory=list)


class EvaluationResponse(BaseModel):
    strengths: list[str]
    missing_questions: list[str]
    reasoning_feedback: str
    safety_concerns: list[str]
    suggested_improvement: str
    overall_score: int
    criteria: dict[str, int]
    mode: Literal["mock"] = "mock"


class SpeechToTextRequest(BaseModel):
    mock_transcript: str | None = None


class SpeechToTextResponse(BaseModel):
    transcript: str
    provider: str
    mode: Literal["stub"] = "stub"


class TextToSpeechRequest(BaseModel):
    text: str


class TextToSpeechResponse(BaseModel):
    audio_text: str
    provider: str
    mode: Literal["stub"] = "stub"

