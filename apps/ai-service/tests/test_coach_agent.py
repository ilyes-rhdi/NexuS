from app.models.schemas import EvaluationRequest, SimulationEvent

from tests.runtime_helpers import build_test_runtime


def chest_pain_case() -> dict:
    return {
        "mustAskTopics": ["onset", "location", "associated_symptoms", "past_medical_history"],
        "redFlagTopics": ["associated_symptoms"],
        "expectedDiagnosticAxes": ["acute coronary syndrome", "pulmonary embolism"],
    }


def test_coach_evaluation_returns_structured_feedback() -> None:
    runtime = build_test_runtime()

    response = runtime.evaluate(
        EvaluationRequest(
            case_definition=chest_pain_case(),
            transcript=[
                SimulationEvent(role="student", content="When did it start and where is it?", input_mode="text"),
                SimulationEvent(role="patient", content="Two hours ago in the center.", input_mode="text"),
            ],
        )
    )

    assert isinstance(response.strengths, list)
    assert isinstance(response.missing_questions, list)
    assert isinstance(response.safety_concerns, list)
    assert isinstance(response.criteria, dict)
    assert response.overall_score < 100
    assert "associated symptoms" in response.missing_questions
    assert response.content
