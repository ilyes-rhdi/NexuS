from app.models.schemas import EvaluationRequest, PatientTurnRequest, SimulationEvent
from app.services.simulation_service import SimulationService


def chest_pain_case() -> dict:
    return {
        "openingStatement": "I have had chest pain since this morning.",
        "topicResponses": {
            "onset": "It started two hours ago while I was climbing stairs.",
            "location": "It is central in my chest.",
            "associated_symptoms": "I feel sweaty and short of breath.",
            "past_medical_history": "I have high blood pressure and high cholesterol.",
        },
        "mustAskTopics": ["onset", "location", "associated_symptoms", "past_medical_history"],
        "redFlagTopics": ["associated_symptoms"],
        "expectedDiagnosticAxes": ["acute coronary syndrome", "pulmonary embolism"],
    }


def test_patient_turn_returns_only_asked_topics() -> None:
    service = SimulationService()
    response = service.patient_turn(
        PatientTurnRequest(
            case_definition=chest_pain_case(),
            transcript=[],
            latest_student_message="When did the pain start and where exactly is it?",
        )
    )

    assert "two hours ago" in response.content
    assert "central in my chest" in response.content
    assert response.revealed_topics == ["onset", "location"]


def test_evaluation_flags_missing_red_flags() -> None:
    service = SimulationService()
    evaluation = service.evaluate(
        EvaluationRequest(
            case_definition=chest_pain_case(),
            transcript=[
                SimulationEvent(role="student", content="When did it start and where is it?", input_mode="text"),
                SimulationEvent(role="patient", content="Two hours ago in the center.", input_mode="text"),
            ],
        )
    )

    assert "associated symptoms" in evaluation.missing_questions
    assert "associated symptoms" in evaluation.safety_concerns
    assert evaluation.overall_score < 100

