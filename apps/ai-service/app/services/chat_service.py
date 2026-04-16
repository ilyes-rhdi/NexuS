from __future__ import annotations

from app.models.schemas import ChatRequest, ChatResponse
from app.runtime.service import AgentRuntime


class ChatService:
    def __init__(self, runtime: AgentRuntime) -> None:
        self.runtime = runtime

    def respond(self, request: ChatRequest) -> ChatResponse:
        return self.runtime.respond_chat(request)
