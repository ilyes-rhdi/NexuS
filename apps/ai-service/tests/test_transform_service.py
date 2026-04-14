from app.models.schemas import TransformRequest
from app.services.transform_service import TransformService


def test_summary_uses_first_sentences() -> None:
    service = TransformService()
    response = service.summarize(
        TransformRequest(
            title="Chest pain notes",
            text=(
                "Chest pain needs a structured history. "
                "Learners should ask about red flags early. "
                "Diagnostic reasoning improves when alternatives stay open."
            ),
        )
    )

    assert "structured history" in response.content
    assert "red flags early" in response.content
    assert response.operation == "summary"

