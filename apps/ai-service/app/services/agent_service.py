from __future__ import annotations

from app.models.schemas import AgentExecutionRequest, AgentExecutionResponse, ListAgentsResponse
from app.runtime.service import AgentRuntime


class AgentService:
    def __init__(self, runtime: AgentRuntime) -> None:
        self.runtime = runtime

    def list_agents(self) -> ListAgentsResponse:
        return self.runtime.list_agents()

    def execute(self, request: AgentExecutionRequest) -> AgentExecutionResponse:
        return self.runtime.execute_agent(request)
