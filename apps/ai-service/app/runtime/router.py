from __future__ import annotations

from app.models.schemas import AgentId, RoutingDecision


class RoutingService:
    def route(
        self,
        *,
        requested_agent_id: AgentId | None,
        auto_route: bool,
        input_text: str,
        context: dict,
    ) -> RoutingDecision:
        if requested_agent_id is not None and not auto_route:
            return RoutingDecision(
                requested_agent_id=requested_agent_id,
                resolved_agent_id=requested_agent_id,
                auto_routed=False,
                reason="Direct agent selection requested.",
                confidence=1.0,
            )

        resolved_agent_id, reason, confidence = self._auto_route(input_text=input_text, context=context)
        return RoutingDecision(
            requested_agent_id=requested_agent_id,
            resolved_agent_id=resolved_agent_id,
            auto_routed=True,
            reason=reason,
            confidence=confidence,
        )

    def _auto_route(self, *, input_text: str, context: dict) -> tuple[AgentId, str, float]:
        lowered = input_text.lower()
        if context.get("case_definition"):
            return (
                AgentId.PATIENT_SIMULATOR,
                "Simulation case context is present, so the patient simulator is the safest direct route.",
                0.92,
            )
        if any(keyword in lowered for keyword in {"feedback", "evaluate", "missed", "differential", "red flag"}):
            return (
                AgentId.CLINICAL_COACH,
                "The request is asking for critique, reasoning review, or safety feedback.",
                0.84,
            )
        if any(keyword in lowered for keyword in {"rewrite", "reword", "turn this note", "study notes", "audio-ready"}):
            return (
                AgentId.NOTES,
                "The request is focused on note transformation or restructuring.",
                0.88,
            )
        if any(keyword in lowered for keyword in {"summarize", "summary", "simplify", "document", "resource", "article"}):
            return (
                AgentId.LIBRARIAN,
                "The request is focused on study content review or explanation.",
                0.86,
            )
        return (
            AgentId.ORCHESTRATOR,
            "No specialist pattern dominated, so the orchestrator remains the default educational guide.",
            0.65,
        )
