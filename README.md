# Studio TikTok

Application Mistral Studio qui transforme une idée en histoire TikTok française, puis en vidéo validée par l’utilisateur.

## Architecture

- **Directeur** : coordonne et relit les quatre spécialistes.
- **Scénariste** : crée une histoire originale inspirée de formats TikTok.
- **Raffineur** : affine le scénario.
- **Générateur** : recherche des outils et styles externes, puis génère la vidéo après choix explicite.
- **Analyste** : contrôle la vidéo, résume le résultat et estime prudemment son potentiel viral.

Le workflow `studio-tiktok-production` demande trois validations : scénario, style/fournisseur, puis vidéo finale. **Aucune publication TikTok automatique n’est activée.**

## Configuration

- `MISTRAL_API_KEY` pour les sessions d’agents et les workflows.
- `TAVILY_API_KEY` pour la recherche des outils vidéo.
- `VIDEO_GENERATION_API_URL` et `VIDEO_GENERATION_API_KEY` pour le fournisseur de génération.

Les valeurs se configurent localement dans `.env` et dans Studio comme secrets workspace. Elles ne doivent jamais être commitées.

## Commandes

```bash
bun run install-all
mistral dev
bun run check
bunx nx run worker:semgrep
```

Le déploiement managed se fait depuis un commit GitHub pushé avec `mistral deploy`.
