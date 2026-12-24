"""The app's agent. The Agents SDK's CLI loads `agent` from here (`[tool.mistralai.agents]`).

    mistral dev                   # serves it beside the app's other modules, under $AGENT_NAME
    uv run agents chat .          # chat with it in this process (from apps/agent)
    mistral agents deploy         # run it on the platform as a managed agent

Everything it can do comes from the files its installed capabilities contribute to this package:
`tools/`, `connectors/`, `hooks/`, `mcps/`, `subagents/`, `skills/` and `instructions/`, each created
by the first capability that writes into it (see `mistralai_capabilities.agents.assembly`).
`instructions.md` is the system prompt every composition shares, so it names no capability's tools:
tool-specific guidance belongs in the tool's description, or in a capability's
`instructions/<name>.md` fragment.
"""

from mistralai import agents
from env.agents import env as agent_env
from mistralai_capabilities.agents.assembly import assemble

import agent as package

fields = assemble(package)
fields["tools"] = []

agent = agents.Agent(
    model=agent_env.agent_model,
    name=agent_env.agent_name,
    description="Directeur de production TikTok qui coordonne quatre spécialistes.",
    secrets={
        "TAVILY_API_KEY": agents.MistralSecret(worker_env=True),
        "VIDEO_GENERATION_API_KEY": agents.MistralSecret(worker_env=True),
    },
    **fields,
)
