from app.models.schemas import AgentId
from app.runtime.router import RoutingService


def test_routing_service_prefers_specialists_for_clear_requests() -> None:
    router = RoutingService()

    assert (
        router.route(
            requested_agent_id=None,
            auto_route=True,
            input_text="Please summarize this document into study bullets.",
            context={},
        ).resolved_agent_id
        == AgentId.LIBRARIAN
    )
    assert (
        router.route(
            requested_agent_id=None,
            auto_route=True,
            input_text="Rewrite these notes into a tighter revision sheet.",
            context={},
        ).resolved_agent_id
        == AgentId.NOTES
    )
    assert (
        router.route(
            requested_agent_id=None,
            auto_route=True,
            input_text="Give me feedback on missed red flags in this case.",
            context={},
        ).resolved_agent_id
        == AgentId.CLINICAL_COACH
    )
    assert (
        router.route(
            requested_agent_id=None,
            auto_route=True,
            input_text="Can you answer as the patient in this case?",
            context={"case_definition": {"openingStatement": "hello"}},
        ).resolved_agent_id
        == AgentId.PATIENT_SIMULATOR
    )


def test_routing_service_honors_direct_selection() -> None:
    router = RoutingService()
    decision = router.route(
        requested_agent_id=AgentId.NOTES,
        auto_route=False,
        input_text="Anything",
        context={},
    )

    assert decision.resolved_agent_id == AgentId.NOTES
    assert decision.auto_routed is False
