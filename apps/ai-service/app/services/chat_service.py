from __future__ import annotations

from app.models.schemas import ChatRequest, ChatResponse
from app.services.text_utils import first_words


class ChatService:
    def respond(self, request: ChatRequest) -> ChatResponse:
        latest_user_message = next(
            (message.content for message in reversed(request.messages) if message.role in {"user", "student"}),
            "",
        )
        context_title = request.context.get("title", "this topic")

        if request.agent_id == "librarian":
            content = (
                f"Key learning takeaways from {context_title}: "
                f"{first_words(latest_user_message or str(request.context.get('documentSummary', '')), 28)} "
                "Focus on the core clinical pattern, the red flags that raise urgency, and the questions that help separate common from dangerous causes. "
                "Use the source as a study aid, not as real-patient guidance."
            )
        elif request.agent_id == "notes":
            content = (
                "Study-note version:\n"
                f"- Core idea: {first_words(latest_user_message, 16)}\n"
                "- What to remember: organize the problem by symptoms, red flags, and likely diagnostic branches.\n"
                "- Exam tip: explain why each question changes the differential."
            )
        else:
            content = (
                "Educational reasoning path:\n"
                f"1. Start by clarifying the main problem: {first_words(latest_user_message, 18)}\n"
                "2. Ask for red flags, timing, severity, and key associated symptoms before narrowing.\n"
                "3. Keep a broad differential early, then explain what data would move you toward or away from each option."
            )

        return ChatResponse(
            agent_id=request.agent_id,
            content=content,
            disclaimers=["Educational content only. Not for real-patient diagnosis or treatment."],
        )

