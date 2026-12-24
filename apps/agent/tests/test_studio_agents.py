import httpx
import pytest
from mistralai import agents
from mistralai_capabilities.agents.assembly import assemble

import agent
from agent.tools.video_generation import generate_video


def test_director_has_four_specialists() -> None:
    fields = assemble(agent)
    specialists = {item.name: item for item in fields["subagents"]}
    assert set(specialists) == {"scenariste", "raffineur", "generateur", "analyste"}
    assert len(specialists["generateur"].tools) == 2
    assert not specialists["scenariste"].tools


@pytest.mark.asyncio
async def test_generate_video_requires_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("VIDEO_GENERATION_API_URL", raising=False)
    monkeypatch.delenv("VIDEO_GENERATION_API_KEY", raising=False)
    with pytest.raises(agents.ToolError, match="pas configurée"):
        await generate_video(prompt="Un chat", style="cartoon", provider="test")


@pytest.mark.asyncio
async def test_generate_video_returns_https_url(monkeypatch: pytest.MonkeyPatch) -> None:
    class Response:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict[str, str]:
            return {"video_url": "https://cdn.test/video.mp4"}

    class Client:
        def __init__(self, **kwargs: object) -> None:
            return None

        async def __aenter__(self) -> "Client":
            return self

        async def __aexit__(self, *args: object) -> None:
            return None

        async def post(self, url: str, json: dict, headers: dict) -> Response:
            assert url == "https://generator.test/v1/videos"
            assert headers["Idempotency-Key"].startswith("video-")
            return Response()

    monkeypatch.setenv("VIDEO_GENERATION_API_URL", "https://generator.test/v1/videos")
    monkeypatch.setenv("VIDEO_GENERATION_API_KEY", "test-key")
    monkeypatch.setattr(httpx, "AsyncClient", Client)
    result = await generate_video(prompt="Un chat", style="cartoon", provider="test")
    assert result == {
        "video_url": "https://cdn.test/video.mp4",
        "provider": "test",
        "style": "cartoon",
    }
