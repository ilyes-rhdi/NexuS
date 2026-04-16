from app.models.schemas import TransformRequest

from tests.runtime_helpers import build_test_runtime


def test_librarian_summary_transform_returns_structured_payload() -> None:
    runtime = build_test_runtime()

    response = runtime.transform(
        "summary",
        TransformRequest(
            title="Chest pain notes",
            source_type="document",
            text=(
                "Chest pain needs a structured history. "
                "Learners should ask about red flags early. "
                "Diagnostic reasoning improves when alternatives stay open."
            ),
        ),
    )

    assert response.operation == "summary"
    assert response.agent_id.value == "librarian"
    assert response.result.summary
    assert response.result.version_metadata.operation == "summary"


def test_notes_transform_returns_versioned_metadata() -> None:
    runtime = build_test_runtime()

    response = runtime.transform(
        "study_notes",
        TransformRequest(
            title="Ward round note",
            source_type="note",
            text="Chest pain, sweating, and exertional tightness should trigger a focused ACS history.",
            instructions="Emphasize study bullets.",
        ),
    )

    assert response.agent_id.value == "notes"
    assert response.result.version_metadata.agent_id.value == "notes"
    assert response.result.version_metadata.instructions_applied == "Emphasize study bullets."
    assert response.result.content
