import os
from datetime import timedelta

import mistralai.workflows as workflows
from env.agents import env as agent_env
from mistralai.agents import agents

TURN_WAIT_SECONDS = 10 * 60


def agents_client() -> agents.Client:
    api_key = os.environ.get("MISTRAL_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("MISTRAL_API_KEY doit être configuré pour ouvrir la session de l'agent.")
    return agents.Client(api_key=api_key)


@workflows.activity(start_to_close_timeout=timedelta(seconds=45), retry_policy_max_attempts=3)
async def create_session(idempotency_key: str) -> str:
    async with agents_client() as client:
        session = await agents.Agent.load_from(
            agent_name=agent_env.agent_name,
            client=client,
        ).start_session(idempotency_key=idempotency_key)
        return session.id


@workflows.activity(start_to_close_timeout=timedelta(minutes=12), retry_policy_max_attempts=3)
async def run_session_turn(session_id: str, turn_id: str, prompt: str) -> str:
    async with agents_client() as client:
        session = agents.Agent.load_from(
            agent_name=agent_env.agent_name,
            client=client,
        ).session(session_id)
        match await session.run(prompt, idempotency_key=turn_id, timeout=TURN_WAIT_SECONDS):
            case agents.Completed(text=text):
                return str(text or "").strip()
            case agents.Running():
                raise RuntimeError("Le tour de l'agent est encore en cours")
            case state:
                raise RuntimeError(f"Le tour de l'agent ne s'est pas terminé : {type(state).__name__}")
