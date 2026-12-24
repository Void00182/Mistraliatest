import hashlib
import os
from typing import Annotated

import httpx
from mistralai import agents
from pydantic import Field


@agents.tool
async def generate_video(
    prompt: Annotated[str, Field(description="Scénario complet de la vidéo", max_length=4000)],
    style: Annotated[str, Field(description="Style visuel choisi par l'utilisateur")],
    provider: Annotated[str, Field(description="Fournisseur de génération choisi par l'utilisateur")],
    duration_seconds: Annotated[int, Field(ge=15, le=180)] = 60,
) -> dict[str, str]:
    """Génère une vidéo via le fournisseur configuré, sans la publier."""
    api_url = os.environ.get("VIDEO_GENERATION_API_URL", "").strip()
    api_key = os.environ.get("VIDEO_GENERATION_API_KEY", "").strip()
    if not api_url or not api_key:
        raise agents.ToolError(
            "La génération vidéo n'est pas configurée. Ajoute VIDEO_GENERATION_API_URL et VIDEO_GENERATION_API_KEY."
        )

    idempotency_key = "video-" + hashlib.sha256(
        f"{prompt}|{style}|{provider}|{duration_seconds}".encode()
    ).hexdigest()[:24]
    payload = {
        "prompt": prompt,
        "style": style,
        "provider": provider,
        "duration_seconds": duration_seconds,
        "idempotency_key": idempotency_key,
    }
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(120)) as client:
            response = await client.post(
                api_url,
                json=payload,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Idempotency-Key": idempotency_key,
                },
            )
            response.raise_for_status()
    except httpx.HTTPError as error:
        raise agents.ToolError(f"Le fournisseur de génération a échoué : {error}") from error

    data = response.json()
    video_url = data.get("video_url")
    if not isinstance(video_url, str) or not video_url.startswith("https://"):
        raise agents.ToolError("Le fournisseur n'a pas retourné d'URL vidéo HTTPS valide.")
    return {"video_url": video_url, "provider": provider, "style": style}


tool = generate_video
