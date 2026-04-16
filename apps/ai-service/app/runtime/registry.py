from __future__ import annotations

from app.core.errors import AgentResolutionError
from app.models.schemas import AgentDescriptor, AgentId
from app.runtime.handlers import BaseAgentHandler


class AgentRegistry:
    def __init__(self, handlers: list[BaseAgentHandler]) -> None:
        self._handlers = {handler.definition.id: handler for handler in handlers}

    def list_agents(self) -> list[AgentDescriptor]:
        return [handler.definition.to_descriptor() for handler in self._handlers.values()]

    def get(self, agent_id: AgentId) -> BaseAgentHandler:
        try:
            return self._handlers[agent_id]
        except KeyError as exc:
            raise AgentResolutionError(
                f"Unknown agent: {agent_id}.",
                details={"agent_id": str(agent_id)},
            ) from exc
