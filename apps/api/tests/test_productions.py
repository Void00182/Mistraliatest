from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from api.routers.api import productions


class FakeExecutions:
    def __init__(self) -> None:
        self.signals: list[tuple[str, str, dict]] = []

    async def query_workflow_execution_async(self, execution_id: str, name: str) -> SimpleNamespace:
        assert execution_id == "exec-1"
        assert name == "get_status"
        return SimpleNamespace(result={"stage": "script_review", "status": "running"})

    async def signal_workflow_execution_async(
        self,
        execution_id: str,
        name: str,
        input: dict,
    ) -> SimpleNamespace:
        self.signals.append((execution_id, name, input))
        return SimpleNamespace(message="accepté")


class FakeWorkflows:
    def __init__(self) -> None:
        self.executions = FakeExecutions()

    async def execute_workflow_async(self, **kwargs: object) -> SimpleNamespace:
        assert kwargs["workflow_identifier"] == "studio-tiktok-production"
        assert kwargs["wait_for_result"] is False
        return SimpleNamespace(execution_id="exec-1", status="RUNNING")


class FakeClient:
    def __init__(self) -> None:
        self.workflows = FakeWorkflows()


@pytest.fixture
def fake_client(monkeypatch: pytest.MonkeyPatch) -> FakeClient:
    client = FakeClient()

    async def get_client() -> FakeClient:
        return client

    monkeypatch.setattr(productions, "get_client", get_client)
    return client


def test_create_production(client: TestClient, fake_client: FakeClient) -> None:
    response = client.post(
        "/api/productions",
        json={"theme": "Un chat", "duration_seconds": 60},
    )
    assert response.status_code == 200
    assert response.json() == {"execution_id": "exec-1", "status": "RUNNING"}


def test_get_production(client: TestClient, fake_client: FakeClient) -> None:
    response = client.get("/api/productions/exec-1")
    assert response.status_code == 200
    assert response.json()["stage"] == "script_review"


def test_decisions_are_forwarded_as_signals(
    client: TestClient,
    fake_client: FakeClient,
) -> None:
    script = client.post(
        "/api/productions/exec-1/script",
        json={"approved": True},
    )
    style = client.post(
        "/api/productions/exec-1/style",
        json={"style": "cartoon", "provider": "test"},
    )
    final = client.post(
        "/api/productions/exec-1/final",
        json={"approved": True},
    )
    assert script.status_code == style.status_code == final.status_code == 200
    assert fake_client.workflows.executions.signals == [
        ("exec-1", "script_decision", {"approved": True, "feedback": ""}),
        ("exec-1", "style_decision", {"style": "cartoon", "provider": "test"}),
        ("exec-1", "final_decision", {"approved": True, "feedback": ""}),
    ]
