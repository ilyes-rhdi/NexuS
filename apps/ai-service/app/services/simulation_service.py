from __future__ import annotations

from collections.abc import Iterable

from app.models.schemas import EvaluationRequest, EvaluationResponse, PatientTurnRequest, PatientTurnResponse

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


class SimulationService:
    def patient_turn(self, request: PatientTurnRequest) -> PatientTurnResponse:
        case_data = request.case_definition
        topic_responses: dict[str, str] = case_data.get("topicResponses", {})
        opening = case_data.get("openingStatement", "I am not feeling well.")
        latest = request.latest_student_message.lower()
        matched_topics = self._extract_topics(latest, topic_responses.keys())

        if not matched_topics:
            if not request.transcript:
                return PatientTurnResponse(content=opening, revealed_topics=[])

            return PatientTurnResponse(
                content="Could you ask that in a more specific way? I can tell you more about when it started, where it hurts, or other symptoms.",
                revealed_topics=[],
            )

        parts = [topic_responses[topic] for topic in matched_topics if topic in topic_responses]
        response = " ".join(parts) if parts else opening
        return PatientTurnResponse(content=response, revealed_topics=matched_topics)

    def evaluate(self, request: EvaluationRequest) -> EvaluationResponse:
        case_data = request.case_definition
        transcript_text = " ".join(
            event.content.lower() for event in request.transcript if event.role == "student"
        )
        asked_topics = self._extract_topics(transcript_text, TOPIC_KEYWORDS.keys())
        must_ask = case_data.get("mustAskTopics", [])
        red_flag_topics = case_data.get("redFlagTopics", [])

        missing_topics = [topic for topic in must_ask if topic not in asked_topics]
        missed_red_flags = [topic for topic in red_flag_topics if topic not in asked_topics]

        coverage_score = round((len(must_ask) - len(missing_topics)) / max(len(must_ask), 1) * 40)
        safety_score = 20 if not missed_red_flags else max(5, 20 - len(missed_red_flags) * 5)
        reasoning_score = 20 if self._mentions_reasoning(transcript_text, case_data) else 10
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
            "You gathered some clinically useful history before closing the encounter.",
        ]
        if not missed_red_flags:
            strengths.append("You covered important red flags for patient safety.")
        if self._shows_empathy(transcript_text):
            strengths.append("Your wording showed empathy and helped the consultation feel patient-centered.")

        missing_questions = [TOPIC_LABELS.get(topic, topic) for topic in missing_topics[:6]]
        safety_concerns = [TOPIC_LABELS.get(topic, topic) for topic in missed_red_flags]

        reasoning_feedback = (
            "Your reasoning was stronger when your questions explored alternatives rather than locking onto one diagnosis too early."
            if self._mentions_reasoning(transcript_text, case_data)
            else "Your history would be stronger if you stated the main diagnostic branches you were trying to separate while questioning."
        )

        suggested_improvement = (
            "Use a repeatable structure: symptom analysis, associated symptoms, key red flags, focused background history, then a brief summary of your differential."
        )

        return EvaluationResponse(
            strengths=strengths,
            missing_questions=missing_questions,
            reasoning_feedback=reasoning_feedback,
            safety_concerns=safety_concerns,
            suggested_improvement=suggested_improvement,
            overall_score=overall_score,
            criteria=criteria,
        )

    def _extract_topics(self, text: str, allowed_topics: Iterable[str]) -> list[str]:
        matched: list[str] = []
        for topic in allowed_topics:
            keywords = TOPIC_KEYWORDS.get(topic, set())
            if any(keyword in text for keyword in keywords):
                matched.append(topic)
        return matched

    def _mentions_reasoning(self, text: str, case_data: dict) -> bool:
        diagnostic_axes = " ".join(case_data.get("expectedDiagnosticAxes", [])).lower()
        return any(keyword in text for keyword in {"differential", "because", "concern", "likely"}) or any(
            axis in text for axis in diagnostic_axes.split(", ")
        )

    def _shows_empathy(self, text: str) -> bool:
        return any(phrase in text for phrase in {"sorry", "that sounds", "must be", "thank you"})

