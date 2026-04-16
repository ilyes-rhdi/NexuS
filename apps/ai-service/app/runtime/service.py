from __future__ import annotations

import logging
from datetime import UTC, datetime

from app.core.config import Settings
from app.core.errors import ValidationError
from app.models.schemas import (
    AgentExecutionRequest,
    AgentExecutionResponse,
    AgentId,
    ChatMessage,
    ChatRequest,
    ChatResponse,
    EvaluationRequest,
    EvaluationResponse,
    ListAgentsResponse,
    PatientTurnRequest,
    PatientTurnResponse,
    ProviderTrace,
    ResponseModality,
    SessionContext,
    SessionKind,
    SpeechToTextRequest,
    SpeechToTextResponse,
    TextToSpeechRequest,
    TextToSpeechResponse,
    TransformPayload,
    TransformRequest,
    TransformResponse,
    TransformVersionMetadata,
)
from app.providers.base import (
    LLMResponse,
    SpeechToTextProviderRequest,
    SpeechToTextProviderResponse,
    TextToSpeechProviderRequest,
    TextToSpeechProviderResponse,
)
from app.providers.factory import ProviderBundle
from app.runtime.handlers import (
    AgentInvocation,
    ClinicalCoachAgentHandler,
    LibrarianAgentHandler,
    NotesAgentHandler,
    OrchestratorAgentHandler,
    PatientSimulatorAgentHandler,
    iso_now,
)
from app.runtime.definitions import AGENT_DEFINITIONS
from app.runtime.registry import AgentRegistry
from app.runtime.router import RoutingService


logger = logging.getLogger(__name__)


class AgentRuntime:
    def __init__(
        self,
        *,
        settings: Settings,
        providers: ProviderBundle,
        registry: AgentRegistry,
        router: RoutingService,
    ) -> None:
        self.settings = settings
        self.providers = providers
        self.registry = registry
        self.router = router

    def list_agents(self) -> ListAgentsResponse:
        return ListAgentsResponse(agents=self.registry.list_agents())

    def execute_agent(self, request: AgentExecutionRequest) -> AgentExecutionResponse:
        messages = list(request.messages)
        input_text = request.input_text or self._latest_text(messages)
        stt_result = None
        if request.audio_input is not None:
            stt_result = self._transcribe_audio(
                SpeechToTextRequest(
                    audio_base64=request.audio_input.audio_base64,
                    mime_type=request.audio_input.mime_type,
                    language=request.audio_input.language,
                    session=request.session,
                )
            )
            input_text = stt_result.transcript
            messages.append(ChatMessage(role="user", content=stt_result.transcript, timestamp=iso_now()))

        if not input_text:
            raise ValidationError("An input_text, message history, or audio_input is required for agent execution.")

        routing = self.router.route(
            requested_agent_id=request.agent_id,
            auto_route=request.auto_route or request.agent_id is None,
            input_text=input_text,
            context=request.context,
        )
        session = self._build_session(
            session=request.session,
            kind=self._session_kind_from_agent(routing.resolved_agent_id),
            agent_id=routing.resolved_agent_id,
            history=messages,
        )
        result = self.registry.get(routing.resolved_agent_id).execute(
            AgentInvocation(
                input_text=input_text,
                messages=messages,
                context=request.context,
                session=session,
            )
        )

        audio = None
        tts_result = None
        if ResponseModality.AUDIO in request.response_modalities:
            audio = self._synthesize_audio(
                TextToSpeechRequest(
                    text=result.content,
                    voice=request.voice.voice if request.voice else None,
                    audio_format=request.voice.audio_format if request.voice else None,
                    session=session,
                )
            )
            tts_result = audio

        provider_trace = self._provider_trace(
            llm_response=result.llm_response,
            stt_response=stt_result,
            tts_response=tts_result,
            agent_id=routing.resolved_agent_id,
        )

        logger.info(
            "agent_execution agent=%s provider=%s model=%s fallback=%s",
            routing.resolved_agent_id.value,
            provider_trace.llm_provider,
            provider_trace.llm_model,
            provider_trace.fallback_used,
        )

        return AgentExecutionResponse(
            agent_id=routing.resolved_agent_id,
            agent_name=self.registry.get(routing.resolved_agent_id).definition.name,
            content=result.content,
            disclaimers=result.disclaimers,
            routing=routing,
            session=session,
            provider=provider_trace,
            structured_response=result.structured_output.model_dump(),
            audio=audio,
        )

    def respond_chat(self, request: ChatRequest) -> ChatResponse:
        input_text = self._latest_text(request.messages)
        if request.audio_input is not None and not input_text:
            stt_response = self._transcribe_audio(
                SpeechToTextRequest(
                    audio_base64=request.audio_input.audio_base64,
                    mime_type=request.audio_input.mime_type,
                    language=request.audio_input.language,
                    session=request.session,
                )
            )
            request.messages.append(ChatMessage(role="user", content=stt_response.transcript, timestamp=iso_now()))
            input_text = stt_response.transcript
        else:
            stt_response = None

        routing = self.router.route(
            requested_agent_id=request.agent_id,
            auto_route=request.auto_route,
            input_text=input_text,
            context=request.context,
        )
        session = self._build_session(
            session=request.session,
            kind=SessionKind.CHAT,
            agent_id=routing.resolved_agent_id,
            history=request.messages,
        )
        result = self.registry.get(routing.resolved_agent_id).execute(
            AgentInvocation(
                input_text=input_text,
                messages=request.messages,
                context=request.context,
                session=session,
            )
        )
        audio = None
        tts_response = None
        if ResponseModality.AUDIO in request.response_modalities:
            audio = self._synthesize_audio(
                TextToSpeechRequest(
                    text=result.content,
                    voice=request.voice.voice if request.voice else None,
                    audio_format=request.voice.audio_format if request.voice else None,
                    session=session,
                )
            )
            tts_response = audio

        provider_trace = self._provider_trace(
            llm_response=result.llm_response,
            stt_response=stt_response,
            tts_response=tts_response,
            agent_id=routing.resolved_agent_id,
        )

        logger.info(
            "chat_turn agent=%s provider=%s model=%s fallback=%s auto_routed=%s",
            routing.resolved_agent_id.value,
            provider_trace.llm_provider,
            provider_trace.llm_model,
            provider_trace.fallback_used,
            routing.auto_routed,
        )

        return ChatResponse(
            agent_id=routing.resolved_agent_id,
            content=result.content,
            disclaimers=result.disclaimers,
            routing=routing,
            provider=provider_trace,
            session=session,
            structured_response=result.structured_output.model_dump(),
            audio=audio,
            mode=self._llm_mode(result.llm_response),
        )

    def transform(self, operation: str, request: TransformRequest) -> TransformResponse:
        source_text = request.text.strip()
        if not source_text:
            raise ValidationError("Transform requests require non-empty text.")

        session = self._build_session(
            session=request.session,
            kind=SessionKind.TRANSFORM,
            agent_id=self._transform_agent_id(operation),
            history=[],
        )

        if operation in {"summary", "simplify"}:
            librarian = self.registry.get(AgentId.LIBRARIAN)
            assert isinstance(librarian, LibrarianAgentHandler)
            study_payload, llm_response = librarian.study_source(
                source_text=source_text,
                title=request.title or "Untitled source",
                instructions=request.instructions,
            )
            content = study_payload.summary if operation == "summary" else study_payload.simplified_explanation
            result_payload = TransformPayload(
                summary=study_payload.summary,
                simplified_explanation=study_payload.simplified_explanation,
                study_bullets=study_payload.study_bullets,
                transformed_text=content,
                content=content,
                version_metadata=TransformVersionMetadata(
                    operation=operation,
                    source_type=request.source_type,
                    source_title=request.title,
                    source_word_count=len(source_text.split()),
                    created_at=iso_now(),
                    agent_id=AgentId.LIBRARIAN,
                    instructions_applied=request.instructions,
                ),
            )
            agent_id = AgentId.LIBRARIAN
        else:
            notes = self.registry.get(AgentId.NOTES)
            assert isinstance(notes, NotesAgentHandler)
            result_payload, llm_response = notes.transform(
                operation=operation,
                source_type=request.source_type,
                title=request.title or "Untitled note",
                source_text=source_text,
                instructions=request.instructions,
            )
            agent_id = AgentId.NOTES

        return TransformResponse(
            operation=operation,
            content=result_payload.content,
            agent_id=agent_id,
            result=result_payload,
            provider=self._provider_trace(llm_response=llm_response),
            session=session,
            disclaimers=["Educational content only. Not for real-patient diagnosis or treatment."],
            mode=self._llm_mode(llm_response),
        )

    def patient_turn(self, request: PatientTurnRequest) -> PatientTurnResponse:
        patient = self.registry.get(AgentId.PATIENT_SIMULATOR)
        assert isinstance(patient, PatientSimulatorAgentHandler)
        session = self._build_session(
            session=request.session,
            kind=SessionKind.SIMULATION,
            agent_id=AgentId.PATIENT_SIMULATOR,
            history=[
                ChatMessage(role=event.role, content=event.content, timestamp=None)
                for event in request.transcript
            ],
        )
        payload, llm_response = patient.patient_turn(
            case_definition=request.case_definition,
            transcript=request.transcript,
            latest_student_message=request.latest_student_message,
        )
        audio = None
        tts_response = None
        if ResponseModality.AUDIO in request.response_modalities:
            audio = self._synthesize_audio(
                TextToSpeechRequest(
                    text=payload.content,
                    voice=request.voice.voice if request.voice else None,
                    audio_format=request.voice.audio_format if request.voice else None,
                    session=session,
                )
            )
            tts_response = audio

        return PatientTurnResponse(
            content=payload.content,
            revealed_topics=payload.revealed_topics,
            remaining_topics=payload.remaining_topics,
            persona_name=payload.persona_name,
            provider=self._provider_trace(llm_response=llm_response, tts_response=tts_response),
            session=session,
            audio=audio,
            mode=self._llm_mode(llm_response),
        )

    def evaluate(self, request: EvaluationRequest) -> EvaluationResponse:
        coach = self.registry.get(AgentId.CLINICAL_COACH)
        assert isinstance(coach, ClinicalCoachAgentHandler)
        session = self._build_session(
            session=request.session,
            kind=SessionKind.SIMULATION,
            agent_id=AgentId.CLINICAL_COACH,
            history=[
                ChatMessage(role=event.role, content=event.content, timestamp=None)
                for event in request.transcript
            ],
        )
        payload, llm_response = coach.evaluate(
            case_definition=request.case_definition,
            transcript=request.transcript,
        )
        return EvaluationResponse(
            strengths=payload.strengths,
            missing_questions=payload.missing_questions,
            reasoning_feedback=payload.reasoning_feedback,
            safety_concerns=payload.safety_concerns,
            suggested_improvement=payload.suggested_improvement,
            overall_score=payload.overall_score,
            criteria=payload.criteria,
            content=payload.content,
            suggested_next_steps=payload.suggested_next_steps,
            provider=self._provider_trace(llm_response=llm_response),
            session=session,
            mode=self._llm_mode(llm_response),
        )

    def speech_to_text(self, request: SpeechToTextRequest) -> SpeechToTextResponse:
        session = self._build_session(
            session=request.session,
            kind=SessionKind.VOICE,
            agent_id=None,
            history=[],
        )
        provider_response = self.providers.stt.transcribe(
            SpeechToTextProviderRequest(
                audio_base64=request.audio_base64,
                mime_type=request.mime_type,
                language=request.language,
                mock_transcript=request.mock_transcript,
                metadata=request.metadata,
            )
        )
        return self._stt_response(provider_response, session)

    def text_to_speech(self, request: TextToSpeechRequest) -> TextToSpeechResponse:
        session = self._build_session(
            session=request.session,
            kind=SessionKind.VOICE,
            agent_id=None,
            history=[],
        )
        provider_response = self.providers.tts.synthesize(
            TextToSpeechProviderRequest(
                text=request.text,
                voice=request.voice or self.settings.tts_default_voice,
                audio_format=request.audio_format or self.settings.tts_default_audio_format,
                sample_rate_hz=request.sample_rate_hz,
                metadata=request.metadata,
            )
        )
        return self._tts_response(provider_response, session)

    def _transcribe_audio(self, request: SpeechToTextRequest) -> SpeechToTextResponse:
        provider_response = self.providers.stt.transcribe(
            SpeechToTextProviderRequest(
                audio_base64=request.audio_base64,
                mime_type=request.mime_type,
                language=request.language,
                mock_transcript=request.mock_transcript,
                metadata=request.metadata,
            )
        )
        session = self._build_session(
            session=request.session,
            kind=SessionKind.VOICE,
            agent_id=None,
            history=[],
        )
        return self._stt_response(provider_response, session)

    def _synthesize_audio(self, request: TextToSpeechRequest) -> TextToSpeechResponse:
        provider_response = self.providers.tts.synthesize(
            TextToSpeechProviderRequest(
                text=request.text,
                voice=request.voice or self.settings.tts_default_voice,
                audio_format=request.audio_format or self.settings.tts_default_audio_format,
                sample_rate_hz=request.sample_rate_hz,
                metadata=request.metadata,
            )
        )
        session = self._build_session(
            session=request.session,
            kind=SessionKind.VOICE,
            agent_id=None,
            history=[],
        )
        return self._tts_response(provider_response, session)

    def _build_session(
        self,
        *,
        session: SessionContext | None,
        kind: SessionKind,
        agent_id: AgentId | None,
        history: list[ChatMessage],
    ) -> SessionContext:
        base = session.model_copy(deep=True) if session is not None else SessionContext()
        timestamp = iso_now()
        if base.session_id is None:
            base.session_id = f"{kind.value}-{datetime.now(UTC).timestamp():.6f}"
            base.started_at = timestamp
        base.kind = kind
        base.agent_id = agent_id
        base.history = history
        base.updated_at = timestamp
        return base

    def _latest_text(self, messages: list[ChatMessage]) -> str:
        for message in reversed(messages):
            if message.role.value in {"user", "student"} and message.content.strip():
                return message.content.strip()
        return ""

    def _session_kind_from_agent(self, agent_id: AgentId) -> SessionKind:
        if agent_id in {AgentId.PATIENT_SIMULATOR, AgentId.CLINICAL_COACH}:
            return SessionKind.SIMULATION
        return SessionKind.CHAT

    def _transform_agent_id(self, operation: str) -> AgentId:
        return AgentId.LIBRARIAN if operation in {"summary", "simplify"} else AgentId.NOTES

    def _provider_trace(
        self,
        *,
        llm_response: LLMResponse | None = None,
        stt_response: SpeechToTextResponse | None = None,
        tts_response: TextToSpeechResponse | None = None,
        agent_id: AgentId | None = None,
    ) -> ProviderTrace:
        fallback_used = False
        details: dict[str, str] = {}
        llm_provider = self.providers.llm.name
        llm_model = self.settings.llm_model

        if agent_id is not None:
            details["agent_id"] = agent_id.value

        if llm_response is not None:
            llm_provider = llm_response.provider
            llm_model = llm_response.model or llm_model
            fallback_used = fallback_used or llm_response.fallback_used
            if llm_response.raw.get("fallback_reason"):
                details["llm_fallback_reason"] = str(llm_response.raw["fallback_reason"])

        if stt_response is not None:
            fallback_used = fallback_used or (stt_response.metadata.get("fallback_used") is True)
        if tts_response is not None:
            fallback_used = fallback_used or (tts_response.metadata.get("fallback_used") is True)

        return ProviderTrace(
            llm_provider=llm_provider,
            llm_model=llm_model,
            stt_provider=stt_response.provider if stt_response else self.providers.stt.name,
            tts_provider=tts_response.provider if tts_response else self.providers.tts.name,
            fallback_used=fallback_used,
            details=details,
        )

    def _llm_mode(self, llm_response: LLMResponse | None) -> str:
        if llm_response is not None:
            return "placeholder" if llm_response.provider.startswith("mock") else "operational"
        return "placeholder" if self.providers.llm.is_placeholder else "operational"

    def _stt_response(
        self,
        provider_response: SpeechToTextProviderResponse,
        session: SessionContext,
    ) -> SpeechToTextResponse:
        metadata = dict(provider_response.raw)
        metadata["fallback_used"] = provider_response.fallback_used
        return SpeechToTextResponse(
            transcript=provider_response.transcript,
            provider=provider_response.provider,
            language=provider_response.language,
            duration_ms=provider_response.duration_ms,
            metadata=metadata,
            session=session,
            mode="placeholder" if self.providers.stt.is_placeholder else "operational",
        )

    def _tts_response(
        self,
        provider_response: TextToSpeechProviderResponse,
        session: SessionContext,
    ) -> TextToSpeechResponse:
        metadata = dict(provider_response.raw)
        metadata["fallback_used"] = provider_response.fallback_used
        return TextToSpeechResponse(
            audio_text=provider_response.audio_text,
            provider=provider_response.provider,
            voice=provider_response.voice,
            audio_format=provider_response.audio_format,
            audio_base64=provider_response.audio_base64,
            metadata=metadata,
            session=session,
            mode="placeholder" if self.providers.tts.is_placeholder else "operational",
        )


def build_agent_runtime(settings: Settings, providers: ProviderBundle) -> AgentRuntime:
    registry = AgentRegistry(
        handlers=[
            OrchestratorAgentHandler(
                definition=AGENT_DEFINITIONS[AgentId.ORCHESTRATOR],
                llm_provider=providers.llm,
                settings=settings,
            ),
            ClinicalCoachAgentHandler(
                definition=AGENT_DEFINITIONS[AgentId.CLINICAL_COACH],
                llm_provider=providers.llm,
                settings=settings,
            ),
            PatientSimulatorAgentHandler(
                definition=AGENT_DEFINITIONS[AgentId.PATIENT_SIMULATOR],
                llm_provider=providers.llm,
                settings=settings,
            ),
            LibrarianAgentHandler(
                definition=AGENT_DEFINITIONS[AgentId.LIBRARIAN],
                llm_provider=providers.llm,
                settings=settings,
            ),
            NotesAgentHandler(
                definition=AGENT_DEFINITIONS[AgentId.NOTES],
                llm_provider=providers.llm,
                settings=settings,
            ),
        ]
    )
    return AgentRuntime(
        settings=settings,
        providers=providers,
        registry=registry,
        router=RoutingService(),
    )
