from __future__ import annotations

from app.models.schemas import TransformRequest, TransformResponse
from app.runtime.service import AgentRuntime


class TransformService:
    def __init__(self, runtime: AgentRuntime) -> None:
        self.runtime = runtime

    def summarize(self, request: TransformRequest) -> TransformResponse:
        return self.runtime.transform("summary", request)

    def rewrite(self, request: TransformRequest) -> TransformResponse:
        return self.runtime.transform("rewrite", request)

    def simplify(self, request: TransformRequest) -> TransformResponse:
        return self.runtime.transform("simplify", request)

    def study_notes(self, request: TransformRequest) -> TransformResponse:
        return self.runtime.transform("study_notes", request)

    def audio_ready(self, request: TransformRequest) -> TransformResponse:
        return self.runtime.transform("audio_ready", request)
