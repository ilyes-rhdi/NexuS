from __future__ import annotations

from app.models.schemas import TransformRequest, TransformResponse
from app.services.text_utils import first_words, normalize_whitespace, split_sentences


class TransformService:
    def summarize(self, request: TransformRequest) -> TransformResponse:
        sentences = split_sentences(request.text)
        summary = " ".join(sentences[:2]) if sentences else first_words(request.text, 40)
        return TransformResponse(operation="summary", content=summary)

    def rewrite(self, request: TransformRequest) -> TransformResponse:
        content = normalize_whitespace(request.text)
        rewritten = (
            f"{request.title or 'Rewritten note'}: {content}. "
            "This version is phrased more clearly for medical education review."
        )
        return TransformResponse(operation="rewrite", content=rewritten)

    def simplify(self, request: TransformRequest) -> TransformResponse:
        content = first_words(request.text, 45)
        simplified = (
            f"In simple terms: {content} "
            "The main goal is to identify the key symptom pattern, check danger signs, and explain your reasoning step by step."
        )
        return TransformResponse(operation="simplify", content=simplified)

    def study_notes(self, request: TransformRequest) -> TransformResponse:
        notes = (
            "Study notes:\n"
            f"- Topic: {request.title or 'Untitled source'}\n"
            f"- Core summary: {first_words(request.text, 22)}\n"
            "- Questions to ask: onset, severity, associated symptoms, and red flags.\n"
            "- Reasoning habit: keep at least 2 to 3 diagnostic branches open before concluding."
        )
        return TransformResponse(operation="study_notes", content=notes)

    def audio_ready(self, request: TransformRequest) -> TransformResponse:
        audio_text = (
            f"Audio-ready study script. {first_words(request.text, 55)} "
            "Pause after each major point and repeat the red flags once more before finishing."
        )
        return TransformResponse(operation="audio_ready", content=audio_text)

