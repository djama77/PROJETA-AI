# Backend PROJETA AI

Première base API du MVP, construite avec FastAPI et SQLAlchemy.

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

## Endpoints initiaux

- `GET /health` : état de l'API.
- `GET /api/v1/projects` : lister les projets.
- `POST /api/v1/projects` : créer un projet.
- `GET /api/v1/projects/{id}` : consulter un projet.
- `PATCH /api/v1/projects/{id}` : modifier un projet.
- `DELETE /api/v1/projects/{id}` : supprimer un projet.\n- `GET /api/v1/projects/{id}/diagnostic` : consulter le diagnostic, les besoins et les parties prenantes.\n- `PUT /api/v1/projects/{id}/diagnostic` : enregistrer l’espace de diagnostic.\n- `POST /api/v1/projects/{id}/diagnostic/validate` : valider le diagnostic selon les rôles autorisés.

Documentation interactive : `http://localhost:8000/docs`.

## Limites et sécurité

Cette base est un socle de développement, pas une version de production. L'authentification, les rôles, les migrations Alembic, les tests automatisés, les limites de taille, la validation de sécurité des fichiers et le stockage documentaire sécurisé restent à mettre en place. Ne pas y déposer de documents confidentiels avant leur implémentation.
