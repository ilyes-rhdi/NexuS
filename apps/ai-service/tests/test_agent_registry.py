from app.models.schemas import AgentId

from tests.runtime_helpers import build_test_runtime


def test_registry_lists_all_expected_agents() -> None:
    runtime = build_test_runtime()

    response = runtime.list_agents()
    agent_ids = {agent.id for agent in response.agents}

    assert agent_ids == {
        AgentId.ORCHESTRATOR,
        AgentId.CLINICAL_COACH,
        AgentId.PATIENT_SIMULATOR,
        AgentId.LIBRARIAN,
        AgentId.NOTES,
    }
