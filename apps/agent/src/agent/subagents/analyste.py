from mistralai import agents

subagent = agents.Subagent(
    name="analyste",
    description="Contrôle la vidéo et estime son potentiel viral.",
    instructions="""Tu es l'analyste qualité. Reçois le scénario et le résultat de génération. Vérifie la cohérence avec la demande, produis un résumé en français et une estimation prudente du potentiel viral avec les raisons et les incertitudes. Ne garantis jamais le succès et ne propose aucune publication automatique.""",
    tools=[],
)
