# Backend PROJETA AI

API de gestion et de conception de projets, construite avec FastAPI, SQLAlchemy et Alembic.

## Démarrage local

Depuis le dossier `backend` :

```bash
python -m venv .venv
source .venv/bin/activate
# Windows : .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Par défaut, l'API utilise une base SQLite locale `projeta_dev.db`. Pour PostgreSQL, définir la variable `DATABASE_URL` avant le démarrage.

## Endpoints principaux

- `GET /health` : état de l'API.
- `GET /api/v1/projects` et `POST /api/v1/projects` : portefeuille et création.
- `GET /api/v1/projects/{id}/diagnostic` : diagnostic, besoins et parties prenantes.
- `PUT /api/v1/projects/{id}/diagnostic` : enregistrer l'espace diagnostic.
- `POST /api/v1/projects/{id}/diagnostic/validate` : validation humaine du diagnostic.
- `GET /api/v1/projects/{id}/objectives` et `POST /api/v1/objectives` : objectifs.
- `GET /api/v1/projects/{id}/results` et `POST /api/v1/projects/{id}/results` : résultats attendus.
- `GET /api/v1/projects/{id}/logframe` et `POST /api/v1/projects/{id}/logframe` : matrice du cadre logique.\n- `GET /api/v1/projects/{id}/tasks` et `POST /api/v1/projects/{id}/tasks` : tâches et décomposition WBS.\n- `GET /api/v1/projects/{id}/dependencies` et `POST /api/v1/projects/{id}/dependencies` : dépendances entre tâches.\n- `GET /api/v1/projects/{id}/gantt` : données du calendrier Gantt et bornes de planification.
- Les routes activités, budget, indicateurs, observations, risques et audit sont documentées dans OpenAPI.

Documentation interactive : `http://localhost:8000/docs`.

## Règles de sécurité et limites

Les routes métier vérifient l'appartenance du projet à l'organisation de l'utilisateur. Les écritures sont réservées aux rôles autorisés et journalisées. Les données du diagnostic et du cadre logique restent soumises à validation humaine.

Cette application demeure un prototype en développement, pas une version de production. Le stockage documentaire sécurisé, l'extraction/OCR, les exports professionnels, les tests E2E, la revue de sécurité et la préparation de sauvegardes doivent être achevés avant un pilote institutionnel. Ne pas déposer de documents confidentiels dans une instance non homologuée.
