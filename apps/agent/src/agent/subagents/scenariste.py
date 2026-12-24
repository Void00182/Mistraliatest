from mistralai import agents

subagent = agents.Subagent(
    name="scenariste",
    description="Crée des histoires TikTok originales en français.",
    instructions="""Tu es le scénariste de la production. À partir du thème reçu par le directeur, écris une histoire TikTok en français, courte et captivante, avec un hook, un développement et une chute. Inspire-toi de formats et tendances sans copier une vidéo, des paroles ou un personnage existant. Retourne seulement le scénario proposé.""",
    tools=[],
)
