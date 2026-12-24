from mistralai import agents
from mistralai.agents.pattern.tool import web_search

from agent.tools.video_generation import generate_video

subagent = agents.Subagent(
    name="generateur",
    description="Trouve des outils vidéo et génère la vidéo validée.",
    instructions="""Tu es le générateur vidéo. Utilise web_search pour trouver des outils et styles externes quand le directeur te demande des options. N'appelle generate_video qu'après un choix explicite de l'utilisateur pour un style et un fournisseur. Ne publie jamais la vidéo. Retourne les options avec leurs liens et coûts quand ils sont disponibles, puis l'URL de la vidéo générée.""",
    tools=[web_search, generate_video],
)
