# LoL Coach

Application qui analyse mes parties de League of Legends **après coup** (post-game),
pas en direct, pour identifier mes erreurs récurrentes.

Les statistiques de chaque partie (early game, combats, vision, objectifs, économie,
survie, macro) sont récupérées via l'API officielle Riot Games (Match-V5) et comparées
à mes propres moyennes passées.

## Installation

1. Cloner le dépôt puis installer les dépendances Python :

   ```bash
   pip install -r requirements.txt
   ```

2. Copier `.env.example` en `.env` et renseigner les informations demandées :

   ```bash
   copy .env.example .env
   ```

   - `RIOT_API_KEY` : ta clé API Riot Games (obtenue sur https://developer.riotgames.com/)
   - `RIOT_PLATFORM` : plateforme du compte (ex. `euw1`)
   - `RIOT_GAME_NAME` / `RIOT_TAG_LINE` : ton Riot ID (pseudo + tag, sans le `#`)

## Lancer l'application

Sous Windows, double-cliquer sur `lancer.bat`, ou en ligne de commande :

```bash
python app.py
```

L'application démarre un serveur Flask local et ouvre automatiquement
`http://127.0.0.1:5000` dans le navigateur.

## État d'avancement

Voir `CLAUDE.md` pour le détail des statistiques suivies et l'état d'avancement du projet.
