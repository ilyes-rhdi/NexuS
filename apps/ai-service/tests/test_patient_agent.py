from app.models.schemas import PatientTurnRequest, SimulationEvent

from tests.runtime_helpers import build_test_runtime


def chest_pain_case() -> dict:
    return {
        "persona": {"name": "Musa Bello", "demeanor": "worried but cooperative"},
        "openingStatement": "I have had chest pain since this morning.",
        "topicResponses": {
            "onset": "It started two hours ago while I was climbing stairs.",
            "location": "It is central in my chest.",
            "associated_symptoms": "I feel sweaty and short of breath.",
            "past_medical_history": "I have high blood pressure and high cholesterol.",
        },
    }


def test_patient_turn_returns_only_asked_topics_and_tracks_remaining_topics() -> None:
    runtime = build_test_runtime()

    response = runtime.patient_turn(
        PatientTurnRequest(
            case_definition=chest_pain_case(),
            transcript=[],
            latest_student_message="When did the pain start and where exactly is it?",
        )
    )

    assert "two hours ago" in response.content
    assert "central in my chest" in response.content
    assert response.revealed_topics == ["onset", "location"]
    assert "associated_symptoms" in response.remaining_topics
    assert response.persona_name == "Musa Bello"


def test_patient_turn_asks_for_more_specific_question_when_needed() -> None:
    runtime = build_test_runtime()

    response = runtime.patient_turn(
        PatientTurnRequest(
            case_definition=chest_pain_case(),
            transcript=[
                SimulationEvent(role="student", content="When did this start?", input_mode="text"),
                SimulationEvent(
                    role="patient",
                    content="It started two hours ago while I was climbing stairs.",
                    input_mode="text",
                ),
            ],
            latest_student_message="Can you tell me more?",
        )
    )

    assert "more specific" in response.content.lower()
