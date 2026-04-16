from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field

from app.core.config import Settings
from app.models.schemas import (
    ChatMessage,
    CoachEvaluationPayload,
    GenericAgentPayload,
    PatientReplyPayload,
    SessionContext,
    StudyPayload,
    TransformPayload,
    TransformVersionMetadata,
)
from app.providers.base import LLMMessage, LLMProvider, LLMRequest, LLMResponse
from app.runtime.definitions import AgentDefinition
from app.services.text_utils import first_words, normalize_whitespace, split_sentences

EDUCATIONAL_DISCLAIMER = "Educational content only. Not for real-patient diagnosis or treatment."

TOPIC_KEYWORDS: dict[str, set[str]] = {
    "onset": {"start", "started", "when", "onset", "began", "happen"},
    "location": {"where", "location", "site", "chest", "abdomen", "pain"},
    "character": {"kind", "feel", "character", "sharp", "pressure", "tight", "ache"},
    "severity": {"severity", "pain score", "scale", "bad", "severe", "out of ten"},
    "radiation": {"spread", "radiate", "move anywhere", "arm", "back", "shoulder"},
    "timing": {"constant", "comes and goes", "timing", "how long"},
    "associated_symptoms": {"breath", "nausea", "vomit", "sweat", "cough", "symptoms", "appetite"},
    "aggravating_factors": {"worse", "aggravate", "trigger", "walking", "moving", "stairs", "coughing"},
    "relieving_factors": {"better", "relieve", "rest", "eases", "help"},
    "red_flags": {"faint", "collapse", "lightheaded", "bleeding", "danger", "red flag"},
    "past_medical_history": {"medical history", "conditions", "illness", "healthy", "history"},
    "medications": {"medications", "medicine", "drug", "tablets", "take anything"},
    "allergies": {"allergy", "allergies"},
    "social_history": {"smoke", "alcohol", "job", "exercise", "social"},
    "family_history": {"family", "relative", "parents", "brother", "sister"},
    "bowel_symptoms": {"bowel", "diarrhea", "constipation", "stool"},
    "urinary_symptoms": {"urine", "urinary", "pee", "burning"},
    "fever": {"fever", "temperature", "chills", "hot"},
    "gynecologic_history": {"period", "pregnant", "pregnancy", "menstrual", "last menstrual"},
    "ideas_concerns_expectations": {"worried", "concern", "thinking", "expect"},
}

TOPIC_LABELS = {
    "onset": "onset and progression",
    "location": "pain location",
    "character": "pain character",
    "severity": "pain severity",
    "radiation": "radiation of pain",
    "timing": "timing and duration",
    "associated_symptoms": "associated symptoms",
    "aggravating_factors": "aggravating factors",
    "relieving_factors": "relieving factors",
    "red_flags": "red-flag symptoms",
    "past_medical_history": "past medical history",
    "medications": "medication history",
    "allergies": "allergy history",
    "social_history": "social history",
    "family_history": "family history",
    "bowel_symptoms": "bowel symptoms",
    "urinary_symptoms": "urinary symptoms",
    "fever": "fever or systemic upset",
    "gynecologic_history": "gynecologic history",
    "ideas_concerns_expectations": "patient concerns",
}


class TransformDraft(BaseModel):
    summary: str | None = None
    simplified_explanation: str | None = None
    rewritten_text: str | None = None
    study_bullets: list[str] = Field(default_factory=list)
    transformed_text: str | None = None
    audio_script: str | None = None
    content: str


@dataclass
class AgentInvocation:
    input_text: str
    messages: list[ChatMessage]
    context: dict[str, Any]
    session: SessionContext


@dataclass
class AgentResult:
    content: str
    structured_output: BaseModel
    disclaimers: list[str]
    llm_response: LLMResponse | None = None


def iso_now() -> str:
    return datetime.now(UTC).isoformat()


class BaseAgentHandler(ABC):
    def __init__(self, definition: AgentDefinition, llm_provider: LLMProvider, settings: Settings) -> None:
        self.definition = definition
        self.llm_provider = llm_provider
        self.settings = settings

    @abstractmethod
    def execute(self, invocation: AgentInvocation) -> AgentResult:
        raise NotImplementedError

    def _latest_text(self, invocation: AgentInvocation) -> str:
        if normalize_whitespace(invocation.input_text):
            return normalize_whitespace(invocation.input_text)

        for message in reversed(invocation.messages):
            if message.role.value in {"user", "student"} and normalize_whitespace(message.content):
                return normalize_whitespace(message.content)

        return ""

    def _structured_llm(
        self,
        *,
        schema: type[BaseModel],
        user_prompt: str,
        context: dict[str, Any],
    ) -> tuple[BaseModel, LLMResponse] | None:
        if self.llm_provider.is_placeholder:
            return None

        response = self.llm_provider.generate(
            LLMRequest(
                model=self.settings.llm_model,
                messages=[
                    LLMMessage(role="system", content=self.definition.system_prompt),
                    LLMMessage(role="user", content=user_prompt),
                ],
                response_format="json_schema",
                json_schema=schema.model_json_schema(),
                schema_name=schema.__name__,
                temperature=self.settings.llm_temperature,
                max_tokens=self.settings.llm_max_tokens,
                metadata={"agent_id": self.definition.id.value, **context},
            )
        )

        if response.structured_content is None:
            return None

        return schema.model_validate(response.structured_content), response

    def _default_generic_payload(self, text: str) -> GenericAgentPayload:
        return GenericAgentPayload(
            content=text,
            sections={"focus": text},
            bullets=[],
        )

    def _text_llm(
        self,
        *,
        user_prompt: str,
        context: dict[str, Any],
    ) -> LLMResponse | None:
        if self.llm_provider.is_placeholder:
            return None

        return self.llm_provider.generate(
            LLMRequest(
                model=self.settings.llm_model,
                messages=[
                    LLMMessage(role="system", content=self.definition.system_prompt),
                    LLMMessage(role="user", content=user_prompt),
                ],
                response_format="text",
                temperature=self.settings.llm_temperature,
                max_tokens=self.settings.llm_max_tokens,
                metadata={"agent_id": self.definition.id.value, **context},
            )
        )


class OrchestratorAgentHandler(BaseAgentHandler):
    def execute(self, invocation: AgentInvocation) -> AgentResult:
        latest_text = self._latest_text(invocation)
        prompt = (
            "Provide a concise educational response for the learner. Return a calm plan with a brief "
            "frame for the next step.\n\n"
            f"Latest learner request: {latest_text or 'No learner text provided.'}\n"
            f"Context: {invocation.context}"
        )

        structured = self._structured_llm(
            schema=GenericAgentPayload,
            user_prompt=prompt,
            context={"mode": "generic"},
        )
        if structured is not None:
            payload, response = structured
            return AgentResult(
                content=payload.content,
                structured_output=payload,
                disclaimers=[EDUCATIONAL_DISCLAIMER],
                llm_response=response,
            )

        text_response = self._text_llm(
            user_prompt=prompt,
            context={"mode": "generic_text_fallback"},
        )
        if text_response is not None and normalize_whitespace(text_response.content):
            payload = self._default_generic_payload(normalize_whitespace(text_response.content))
            return AgentResult(
                content=payload.content,
                structured_output=payload,
                disclaimers=[EDUCATIONAL_DISCLAIMER],
                llm_response=text_response,
            )

        payload = GenericAgentPayload(
            content=(
                "Educational reasoning path: clarify the main problem, screen for red flags, and "
                "state the diagnostic branches you are trying to separate before narrowing."
            ),
            sections={
                "approach": "Clarify the problem, then test competing explanations with focused questions.",
                "boundary": "Use this for learning only, not real-patient management.",
            },
            bullets=[
                "Start broad before narrowing.",
                "Name the red flags you still need to exclude.",
                "Explain why each next question matters.",
            ],
        )
        return AgentResult(
            content=payload.content,
            structured_output=payload,
            disclaimers=[EDUCATIONAL_DISCLAIMER],
        )


class LibrarianAgentHandler(BaseAgentHandler):
    def execute(self, invocation: AgentInvocation) -> AgentResult:
        source_text = invocation.context.get("source_text") or self._latest_text(invocation)
        title = invocation.context.get("title", "Study topic")
        instructions = invocation.context.get("instructions", "")
        payload, response = self.study_source(
            source_text=source_text,
            title=title,
            instructions=instructions,
        )
        return AgentResult(
            content=payload.content,
            structured_output=payload,
            disclaimers=[EDUCATIONAL_DISCLAIMER],
            llm_response=response,
        )

    def study_source(
        self,
        *,
        source_text: str,
        title: str,
        instructions: str | None = None,
    ) -> tuple[StudyPayload, LLMResponse | None]:
        prompt = (
            "Summarize this educational source for clinical reasoning study. Return JSON with "
            "summary, simplified_explanation, study_bullets, and content.\n\n"
            f"Title: {title}\n"
            f"Instructions: {instructions or 'None'}\n"
            f"Source:\n{source_text}"
        )
        structured = self._structured_llm(
            schema=StudyPayload,
            user_prompt=prompt,
            context={"mode": "study_transform", "title": title},
        )
        if structured is not None:
            payload, response = structured
            return payload, response

        sentences = split_sentences(source_text)
        summary = " ".join(sentences[:2]) if sentences else first_words(source_text, 38)
        payload = StudyPayload(
            summary=summary,
            simplified_explanation=(
                f"In simpler study terms: {first_words(source_text, 45)} "
                "Focus on the key symptom pattern, the red flags, and the questions that narrow the differential."
            ),
            study_bullets=[
                "Identify the presenting pattern first.",
                "Check urgent red flags early.",
                "Keep alternative explanations open while questioning.",
            ],
            content=summary,
        )
        return payload, None


class NotesAgentHandler(BaseAgentHandler):
    def execute(self, invocation: AgentInvocation) -> AgentResult:
        latest_text = invocation.context.get("source_text") or self._latest_text(invocation)
        prompt = (
            "Rewrite this note into a cleaner educational format. Return JSON with content, sections, "
            "and bullets.\n\n"
            f"Note text:\n{latest_text}"
        )
        structured = self._structured_llm(
            schema=GenericAgentPayload,
            user_prompt=prompt,
            context={"mode": "generic_note_support"},
        )
        if structured is not None:
            payload, response = structured
            return AgentResult(
                content=payload.content,
                structured_output=payload,
                disclaimers=[EDUCATIONAL_DISCLAIMER],
                llm_response=response,
            )

        text_response = self._text_llm(
            user_prompt=prompt,
            context={"mode": "generic_note_support_text_fallback"},
        )
        if text_response is not None and normalize_whitespace(text_response.content):
            payload = self._default_generic_payload(normalize_whitespace(text_response.content))
            return AgentResult(
                content=payload.content,
                structured_output=payload,
                disclaimers=[EDUCATIONAL_DISCLAIMER],
                llm_response=text_response,
            )

        payload = GenericAgentPayload(
            content="Rewrite the note around the core problem, the important red flags, and the reasoning checkpoints.",
            sections={
                "structure": "Problem summary, key questions, red flags, and reasoning checkpoints.",
            },
            bullets=[
                "Keep terminology clear and concise.",
                "Separate observations from conclusions.",
                "Preserve the educational safety boundary.",
            ],
        )
        return AgentResult(
            content=payload.content,
            structured_output=payload,
            disclaimers=[EDUCATIONAL_DISCLAIMER],
        )

    def transform(
        self,
        *,
        operation: str,
        source_type: str,
        title: str,
        source_text: str,
        instructions: str | None = None,
    ) -> tuple[TransformPayload, LLMResponse | None]:
        prompt = (
            "Transform this study note and return JSON with summary, simplified_explanation, "
            "rewritten_text, study_bullets, transformed_text, audio_script, and content.\n\n"
            f"Operation: {operation}\n"
            f"Source type: {source_type}\n"
            f"Title: {title}\n"
            f"Instructions: {instructions or 'None'}\n"
            f"Source text:\n{source_text}"
        )
        structured = self._structured_llm(
            schema=TransformDraft,
            user_prompt=prompt,
            context={"mode": "notes_transform", "operation": operation, "title": title},
        )
        if structured is not None:
            draft, response = structured
            return self._with_version_metadata(
                draft=draft,
                operation=operation,
                source_type=source_type,
                title=title,
                source_text=source_text,
                instructions=instructions,
            ), response

        return self._fallback_transform(
            operation=operation,
            source_type=source_type,
            title=title,
            source_text=source_text,
            instructions=instructions,
        ), None

    def _fallback_transform(
        self,
        *,
        operation: str,
        source_type: str,
        title: str,
        source_text: str,
        instructions: str | None,
    ) -> TransformPayload:
        summary = " ".join(split_sentences(source_text)[:2]) or first_words(source_text, 36)
        simplified = (
            f"In simpler study language: {first_words(source_text, 45)} "
            "Focus on the main pattern, urgent concerns, and why each question changes the differential."
        )
        study_bullets = [
            "Clarify the presenting problem.",
            "Name the red flags to exclude.",
            "State the main diagnostic branches.",
        ]
        rewritten = f"{title}: {normalize_whitespace(source_text)}"
        audio_script = (
            f"Audio study script. {first_words(source_text, 55)} "
            "Pause after each key point and repeat the safety concerns once more."
        )

        content = {
            "summary": summary,
            "rewrite": rewritten,
            "simplify": simplified,
            "study_notes": "\n".join(f"- {bullet}" for bullet in study_bullets),
            "audio_ready": audio_script,
        }.get(operation, rewritten)

        draft = TransformDraft(
            summary=summary,
            simplified_explanation=simplified,
            rewritten_text=rewritten,
            study_bullets=study_bullets,
            transformed_text=content,
            audio_script=audio_script,
            content=content,
        )
        return self._with_version_metadata(
            draft=draft,
            operation=operation,
            source_type=source_type,
            title=title,
            source_text=source_text,
            instructions=instructions,
        )

    def _with_version_metadata(
        self,
        *,
        draft: TransformDraft,
        operation: str,
        source_type: str,
        title: str,
        source_text: str,
        instructions: str | None,
    ) -> TransformPayload:
        return TransformPayload(
            summary=draft.summary,
            simplified_explanation=draft.simplified_explanation,
            rewritten_text=draft.rewritten_text,
            study_bullets=draft.study_bullets,
            transformed_text=draft.transformed_text,
            audio_script=draft.audio_script,
            content=draft.content,
            version_metadata=TransformVersionMetadata(
                operation=operation,
                source_type=source_type,
                source_title=title,
                source_word_count=len(normalize_whitespace(source_text).split()),
                created_at=iso_now(),
                agent_id=self.definition.id,
                instructions_applied=instructions,
            ),
        )


class PatientSimulatorAgentHandler(BaseAgentHandler):
    def execute(self, invocation: AgentInvocation) -> AgentResult:
        case_definition = invocation.context.get("case_definition")
        if not isinstance(case_definition, dict):
            payload = PatientReplyPayload(
                content="I need a simulation case context before I can respond as a patient.",
                revealed_topics=[],
                remaining_topics=[],
            )
            return AgentResult(
                content=payload.content,
                structured_output=payload,
                disclaimers=[EDUCATIONAL_DISCLAIMER],
            )

        payload, response = self.patient_turn(
            case_definition=case_definition,
            transcript=invocation.context.get("transcript", []),
            latest_student_message=self._latest_text(invocation),
        )
        return AgentResult(
            content=payload.content,
            structured_output=payload,
            disclaimers=[EDUCATIONAL_DISCLAIMER],
            llm_response=response,
        )

    def patient_turn(
        self,
        *,
        case_definition: dict[str, Any],
        transcript: list[Any],
        latest_student_message: str,
    ) -> tuple[PatientReplyPayload, LLMResponse | None]:
        topic_responses: dict[str, str] = case_definition.get("topicResponses", {})
        opening = case_definition.get("openingStatement", "I am not feeling well.")
        matched_topics = self._extract_topics(latest_student_message.lower(), topic_responses.keys())
        previously_revealed = self._revealed_topics_from_transcript(transcript, topic_responses.keys())
        remaining_topics = sorted(set(topic_responses.keys()) - set(previously_revealed) - set(matched_topics))
        persona = case_definition.get("persona", {}) if isinstance(case_definition.get("persona"), dict) else {}

        if not matched_topics:
            if not previously_revealed:
                payload = PatientReplyPayload(
                    content=opening,
                    revealed_topics=[],
                    remaining_topics=sorted(topic_responses.keys()),
                    persona_name=persona.get("name"),
                    demeanor=persona.get("demeanor"),
                )
                return payload, None

            payload = PatientReplyPayload(
                content=(
                    "Could you ask that in a more specific way? I can tell you more about when it "
                    "started, where it hurts, or what other symptoms I have noticed."
                ),
                revealed_topics=[],
                remaining_topics=remaining_topics,
                persona_name=persona.get("name"),
                demeanor=persona.get("demeanor"),
            )
            return payload, None

        response_parts = [topic_responses[topic] for topic in matched_topics if topic in topic_responses]
        natural_reply = " ".join(response_parts) if response_parts else opening

        if not self.llm_provider.is_placeholder:
            allowed_facts = {topic: topic_responses[topic] for topic in matched_topics if topic in topic_responses}
            prompt = (
                "Respond as the synthetic patient using only the allowed facts. Stay natural, brief, "
                "and consistent with the persona. Return JSON with content.\n\n"
                f"Persona: {persona}\n"
                f"Allowed facts: {allowed_facts}\n"
                f"Student question: {latest_student_message}"
            )
            structured = self._structured_llm(
                schema=PatientReplyPayload,
                user_prompt=prompt,
                context={"mode": "patient_turn"},
            )
            if structured is not None:
                draft, response = structured
                payload = PatientReplyPayload(
                    content=draft.content,
                    revealed_topics=matched_topics,
                    remaining_topics=remaining_topics,
                    persona_name=persona.get("name"),
                    demeanor=persona.get("demeanor"),
                )
                return payload, response

        payload = PatientReplyPayload(
            content=natural_reply,
            revealed_topics=matched_topics,
            remaining_topics=remaining_topics,
            persona_name=persona.get("name"),
            demeanor=persona.get("demeanor"),
        )
        return payload, None

    def _revealed_topics_from_transcript(
        self,
        transcript: list[Any],
        allowed_topics: Any,
    ) -> list[str]:
        revealed: list[str] = []
        for item in transcript:
            role = getattr(item, "role", None)
            content = getattr(item, "content", "")
            if isinstance(item, dict):
                role = item.get("role", role)
                content = item.get("content", content)
            if role != "student":
                continue
            revealed.extend(self._extract_topics(str(content).lower(), allowed_topics))
        return sorted(set(revealed))

    def _extract_topics(self, text: str, allowed_topics: Any) -> list[str]:
        matched: list[str] = []
        for topic in allowed_topics:
            keywords = TOPIC_KEYWORDS.get(topic, set())
            if any(keyword in text for keyword in keywords):
                matched.append(topic)
        return matched


class ClinicalCoachAgentHandler(BaseAgentHandler):
    def execute(self, invocation: AgentInvocation) -> AgentResult:
        latest_text = self._latest_text(invocation)
        prompt = (
            "Provide educational coaching on the learner's clinical reasoning. Return JSON with content, "
            "sections, and bullets.\n\n"
            f"Learner prompt: {latest_text}\n"
            f"Context: {invocation.context}"
        )
        structured = self._structured_llm(
            schema=GenericAgentPayload,
            user_prompt=prompt,
            context={"mode": "generic_coaching"},
        )
        if structured is not None:
            payload, response = structured
            return AgentResult(
                content=payload.content,
                structured_output=payload,
                disclaimers=[EDUCATIONAL_DISCLAIMER],
                llm_response=response,
            )

        text_response = self._text_llm(
            user_prompt=prompt,
            context={"mode": "generic_coaching_text_fallback"},
        )
        if text_response is not None and normalize_whitespace(text_response.content):
            payload = self._default_generic_payload(normalize_whitespace(text_response.content))
            return AgentResult(
                content=payload.content,
                structured_output=payload,
                disclaimers=[EDUCATIONAL_DISCLAIMER],
                llm_response=text_response,
            )

        payload = GenericAgentPayload(
            content=(
                "State the diagnostic branches you are separating, explain which red flags remain "
                "unchecked, and show how your next question changes the differential."
            ),
            sections={
                "reasoning": "Name the competing explanations before choosing one.",
                "safety": "Screen the urgent red flags that would change pace or concern.",
            },
            bullets=[
                "Explain why each question matters.",
                "Avoid anchoring too early.",
                "Keep the discussion educational rather than patient-care directive.",
            ],
        )
        return AgentResult(
            content=payload.content,
            structured_output=payload,
            disclaimers=[EDUCATIONAL_DISCLAIMER],
        )

    def evaluate(
        self,
        *,
        case_definition: dict[str, Any],
        transcript: list[Any],
    ) -> tuple[CoachEvaluationPayload, LLMResponse | None]:
        heuristic = self._heuristic_evaluation(case_definition=case_definition, transcript=transcript)

        if not self.llm_provider.is_placeholder:
            prompt = (
                "Use the structured evaluation below to produce clearer educational coaching. "
                "Return JSON with the same fields.\n\n"
                f"Case definition: {case_definition}\n"
                f"Transcript: {[self._event_to_dict(item) for item in transcript]}\n"
                f"Heuristic evaluation: {heuristic.model_dump()}"
            )
            structured = self._structured_llm(
                schema=CoachEvaluationPayload,
                user_prompt=prompt,
                context={"mode": "coach_evaluation"},
            )
            if structured is not None:
                payload, response = structured
                return payload, response

        return heuristic, None

    def _heuristic_evaluation(
        self,
        *,
        case_definition: dict[str, Any],
        transcript: list[Any],
    ) -> CoachEvaluationPayload:
        transcript_text = " ".join(
            self._event_to_dict(event)["content"].lower()
            for event in transcript
            if self._event_to_dict(event)["role"] == "student"
        )
        asked_topics = self._extract_topics(transcript_text, TOPIC_KEYWORDS.keys())
        must_ask = case_definition.get("mustAskTopics", [])
        red_flag_topics = case_definition.get("redFlagTopics", [])

        missing_topics = [topic for topic in must_ask if topic not in asked_topics]
        missed_red_flags = [topic for topic in red_flag_topics if topic not in asked_topics]

        coverage_score = round((len(must_ask) - len(missing_topics)) / max(len(must_ask), 1) * 40)
        safety_score = 20 if not missed_red_flags else max(5, 20 - len(missed_red_flags) * 5)
        reasoning_score = 20 if self._mentions_reasoning(transcript_text, case_definition) else 10
        communication_score = 10 if self._shows_empathy(transcript_text) else 6
        structure_score = 10 if len(asked_topics) >= max(4, len(must_ask) // 2) else 5

        criteria = {
            "history_coverage": coverage_score,
            "safety_screening": safety_score,
            "diagnostic_reasoning": reasoning_score,
            "communication": communication_score,
            "structure": structure_score,
        }
        overall_score = sum(criteria.values())

        strengths = [
            "You kept the interview focused on the presenting complaint.",
            "You gathered clinically useful history before closing the encounter.",
        ]
        if not missed_red_flags:
            strengths.append("You covered important red flags for patient safety.")
        if self._shows_empathy(transcript_text):
            strengths.append("Your wording showed empathy and kept the interaction patient-centered.")

        missing_questions = [TOPIC_LABELS.get(topic, topic) for topic in missing_topics[:6]]
        safety_concerns = [TOPIC_LABELS.get(topic, topic) for topic in missed_red_flags]
        reasoning_feedback = (
            "Your reasoning improved when your questions explored alternatives instead of locking onto one diagnosis too early."
            if self._mentions_reasoning(transcript_text, case_definition)
            else "Your history would be stronger if you stated the diagnostic branches you were trying to separate while questioning."
        )
        suggested_improvement = (
            "Use a repeatable structure: symptom analysis, associated symptoms, red flags, focused background history, then a brief differential summary."
        )
        next_steps = [
            "Ask the missing high-yield questions before closing the encounter.",
            "Summarize the leading differential and what evidence supports or weakens each option.",
            "State any remaining safety concerns explicitly.",
        ]

        content = (
            f"Overall score: {overall_score}. Strongest area: {max(criteria, key=criteria.get).replace('_', ' ')}. "
            "Next, tighten red-flag screening and make your diagnostic branches more explicit."
        )
        return CoachEvaluationPayload(
            strengths=strengths,
            missing_questions=missing_questions,
            reasoning_feedback=reasoning_feedback,
            safety_concerns=safety_concerns,
            suggested_improvement=suggested_improvement,
            suggested_next_steps=next_steps,
            overall_score=overall_score,
            criteria=criteria,
            content=content,
        )

    def _event_to_dict(self, event: Any) -> dict[str, str]:
        if isinstance(event, dict):
            return {
                "role": str(event.get("role", "")),
                "content": str(event.get("content", "")),
            }
        return {
            "role": str(getattr(event, "role", "")),
            "content": str(getattr(event, "content", "")),
        }

    def _extract_topics(self, text: str, allowed_topics: Any) -> list[str]:
        matched: list[str] = []
        for topic in allowed_topics:
            keywords = TOPIC_KEYWORDS.get(topic, set())
            if any(keyword in text for keyword in keywords):
                matched.append(topic)
        return matched

    def _mentions_reasoning(self, text: str, case_definition: dict[str, Any]) -> bool:
        axes = " ".join(case_definition.get("expectedDiagnosticAxes", [])).lower()
        return any(keyword in text for keyword in {"differential", "because", "concern", "likely"}) or any(
            axis in text for axis in axes.split(", ")
        )

    def _shows_empathy(self, text: str) -> bool:
        return any(phrase in text for phrase in {"sorry", "that sounds", "must be", "thank you"})
