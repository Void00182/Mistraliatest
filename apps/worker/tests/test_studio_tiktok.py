import asyncio
from datetime import timedelta

import pytest
import mistralai.workflows as workflows
from mistralai.workflows.testing import create_test_worker
from mistralai.workflows.testing.fixtures import (
    clear_dependency_cache,
    event_loop,
    mock_upsert_search_attributes,
    setup_test_config,
    temporal_env,
)

import worker.workflows.studio_tiktok as studio


@pytest.fixture
def fake_agent() -> list:
    @workflows.activity(name="create_session")
    async def create_session(idempotency_key: str) -> str:
        assert idempotency_key.startswith("tiktok-session-")
        return "session-1"

    @workflows.activity(name="run_session_turn")
    async def run_session_turn(session_id: str, turn_id: str, prompt: str) -> str:
        assert session_id == "session-1"
        if turn_id.endswith("-script-0"):
            return "Scénario de test"
        if turn_id.endswith("-options"):
            return "Options de test"
        if turn_id.endswith("-generation"):
            return "Vidéo https://cdn.test/video.mp4"
        if turn_id.endswith("-analysis"):
            return "Analyse de test"
        raise AssertionError(turn_id)

    return [create_session, run_session_turn]


async def wait_for_stage(handle: object, stage: str) -> None:
    for _ in range(100):
        state = await handle.query("get_status")
        if state["stage"] == stage:
            return
        await asyncio.sleep(0.05)
    raise AssertionError(f"Le workflow n'a pas atteint {stage}: {state}")


async def test_production_happy_path(temporal_env, fake_agent: list) -> None:
    async with create_test_worker(
        temporal_env,
        workflows=[studio.StudioTikTokProduction],
        activities=fake_agent,
    ):
        handle = await temporal_env.client.start_workflow(
            "studio-tiktok-production",
            {"theme": "Un chat", "duration_seconds": 60},
            id="test-studio-tiktok",
            task_queue="test-task-queue",
            execution_timeout=timedelta(days=3650),
        )
        await wait_for_stage(handle, "script_review")
        await handle.signal("script_decision", {"approved": True, "feedback": ""})
        await wait_for_stage(handle, "style_review")
        await handle.signal("style_decision", {"style": "cartoon", "provider": "test"})
        await wait_for_stage(handle, "final_review")
        await handle.signal("final_decision", {"approved": True, "feedback": ""})
        result = await asyncio.wait_for(handle.result(), timeout=15)
        assert result["status"] == "completed"
        assert result["video_url"] == "https://cdn.test/video.mp4"
        assert result["analysis"] == "Analyse de test"
