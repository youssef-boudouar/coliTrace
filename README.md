# ColiTrace

API de suivi de colis (FastAPI, SQLAlchemy, PostgreSQL).

## Mise en ligne

L'image Docker contient tout ce qu'il faut. Au démarrage, elle :

1. met la base à jour (`alembic upgrade head`) ;
2. supprime les colis du visiteur de la démo qui ont plus de 24 heures ;
3. lance l'API sur le port `$PORT` (8000 par défaut).

Variables à définir chez l'hébergeur (le détail est dans `.env.example`) :

| Variable | Valeur |
| --- | --- |
| `DATABASE_URL` | l'adresse donnée par l'hébergeur de la base, telle quelle (connexion directe, sans pooler) |
| `JWT_SECRET_KEY` | un long texte aléatoire, par exemple `openssl rand -hex 32` |
| `GROQ_API_KEY` | la clé Groq ; sans elle, l'assistant répond 503 |
| `CORS_ORIGINS` | l'adresse du site, par exemple `["https://mon-site.example"]` |
| `DEMO_VISITOR_CLIENT_ID` | l'id du client visiteur de la démo ; vide = aucun nettoyage |

À savoir :

- **Un seul worker et une seule instance.** La limite de l'assistant (30 questions par 10 minutes, pour tous les visiteurs) est comptée en mémoire. Elle repart de zéro à chaque redémarrage.
- **Le nettoyage n'a lieu qu'au démarrage.** Pour le lancer à la main : `python -m app.scripts.nettoyer_demo`.
- **Les preuves de livraison sont dans `/app/uploads`.** Sans volume à cet endroit, elles disparaissent à chaque redémarrage.
- **Premier gestionnaire :** `python -m app.scripts.creer_gestionnaire --email ...`, avec le `DATABASE_URL` de la base en ligne.

Essai en local :

```bash
docker build -t colitrace-api .
docker run --rm -p 8001:8000 --add-host host.docker.internal:host-gateway \
  -e DATABASE_URL=postgresql://sdms:sdms@host.docker.internal:5433/colitrace \
  -e JWT_SECRET_KEY=essai-local-seulement-pas-un-vrai-secret \
  colitrace-api
```
