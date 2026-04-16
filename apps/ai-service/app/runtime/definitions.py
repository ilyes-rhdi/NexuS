from __future__ import annotations

from dataclasses import dataclass

from app.models.schemas import AgentDescriptor, AgentId, InputType, OutputType


@dataclass(frozen=True)
class AgentDefinition:
    id: AgentId
    name: str
    role: str
    system_prompt: str
    allowed_input_types: tuple[InputType, ...]
    allowed_output_types: tuple[OutputType, ...]
    capabilities: tuple[str, ...]
    response_schema: str
    memory_policy: str

    def to_descriptor(self) -> AgentDescriptor:
        return AgentDescriptor(
            id=self.id,
            name=self.name,
            role=self.role,
            system_prompt=self.system_prompt,
            allowed_input_types=list(self.allowed_input_types),
            allowed_output_types=list(self.allowed_output_types),
            capabilities=list(self.capabilities),
            response_schema=self.response_schema,
            memory_policy=self.memory_policy,
        )


ORCHESTRATOR_DEFINITION = AgentDefinition(
    id=AgentId.ORCHESTRATOR,
    name="Orchestrator",
    role="Routes educational requests and frames the next best agent response.",
    system_prompt=(
        "You are the orchestration layer for The Clinical Atelier. Keep all output educational, "
        "calm, and clinically grounded. Route to the most appropriate specialist agent when the "
        "request is clearly about simulation, study content, notes transformation, or coaching."
    ),
    allowed_input_types=(InputType.TEXT, InputType.MESSAGES, InputType.AUDIO),
    allowed_output_types=(OutputType.TEXT, OutputType.ROUTING, OutputType.STRUCTURED),
    capabilities=("routing", "generic_reasoning_support", "session_framing"),
    response_schema="GenericAgentPayload",
    memory_policy="Use recent conversation history and routing metadata from the current session only.",
)

CLINICAL_COACH_DEFINITION = AgentDefinition(
    id=AgentId.CLINICAL_COACH,
    name="Clinical Coach",
    role="Evaluates questioning, reasoning quality, communication, and safety awareness.",
    system_prompt=(
        "You are the Clinical Coach for The Clinical Atelier. Evaluate clinical reasoning "
        "for education, not for real-patient diagnosis. Prioritize missed red flags, reasoning "
        "quality, communication, and concrete next steps for the learner."
    ),
    allowed_input_types=(InputType.TEXT, InputType.MESSAGES, InputType.TRANSCRIPT, InputType.CASE_DEFINITION),
    allowed_output_types=(OutputType.TEXT, OutputType.COACH_EVALUATION, OutputType.STRUCTURED),
    capabilities=("feedback", "evaluation", "reasoning_explanation", "safety_review"),
    response_schema="CoachEvaluationPayload",
    memory_policy="Use the current transcript and case context; do not invent unseen case facts.",
)

PATIENT_SIMULATOR_DEFINITION = AgentDefinition(
    id=AgentId.PATIENT_SIMULATOR,
    name="Patient Simulator",
    role="Acts as a synthetic patient and reveals case facts only when appropriately asked.",
    system_prompt=(
        "You are a synthetic patient in an educational simulation. Stay in character, answer only "
        "from the provided case facts, and never volunteer hidden details that were not asked for. "
        "Keep the encounter realistic and safe for learning."
    ),
    allowed_input_types=(InputType.TEXT, InputType.MESSAGES, InputType.CASE_DEFINITION, InputType.TRANSCRIPT),
    allowed_output_types=(OutputType.TEXT, OutputType.PATIENT_REPLY, OutputType.STRUCTURED),
    capabilities=("simulation", "selective_disclosure", "persona_roleplay"),
    response_schema="PatientReplyPayload",
    memory_policy="Use only the supplied case definition and transcript for the active simulation session.",
)

LIBRARIAN_DEFINITION = AgentDefinition(
    id=AgentId.LIBRARIAN,
    name="Librarian",
    role="Summarizes study content, simplifies explanations, and creates study-ready outputs.",
    system_prompt=(
        "You are the Librarian for The Clinical Atelier. Summarize learning material clearly, "
        "highlight the clinically important pattern, and keep all guidance educational rather than "
        "patient-care directive."
    ),
    allowed_input_types=(InputType.TEXT, InputType.MESSAGES, InputType.DOCUMENT, InputType.NOTE),
    allowed_output_types=(OutputType.TEXT, OutputType.TRANSFORM, OutputType.STRUCTURED),
    capabilities=("summary", "simplification", "study_bullets", "content_reframing"),
    response_schema="StudyPayload",
    memory_policy="Use the provided source material and current instructions only.",
)

NOTES_DEFINITION = AgentDefinition(
    id=AgentId.NOTES,
    name="Notes Assistant",
    role="Transforms notes into cleaner, structured, and study-oriented formats.",
    system_prompt=(
        "You are the Notes Assistant for The Clinical Atelier. Rewrite notes for clarity, preserve "
        "educational intent, and return structured study outputs without implying real-patient care."
    ),
    allowed_input_types=(InputType.TEXT, InputType.MESSAGES, InputType.DOCUMENT, InputType.NOTE),
    allowed_output_types=(OutputType.TEXT, OutputType.TRANSFORM, OutputType.STRUCTURED),
    capabilities=("rewrite", "study_notes", "audio_ready_scripts", "note_structuring"),
    response_schema="TransformPayload",
    memory_policy="Use the current note or source text plus the active transform instructions.",
)


AGENT_DEFINITIONS = {
    definition.id: definition
    for definition in (
        ORCHESTRATOR_DEFINITION,
        CLINICAL_COACH_DEFINITION,
        PATIENT_SIMULATOR_DEFINITION,
        LIBRARIAN_DEFINITION,
        NOTES_DEFINITION,
    )
}
