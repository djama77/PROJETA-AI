# Backend PROJETA AI

API de gestion et de conception de projets, construite avec FastAPI, SQLAlchemy et Alembic.

## Démarrage local

Depuis le dossier `backend` :

```bash
python -m venv .venv
source .venv/bin/activate
# Windows : .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Par défaut, l'API utilise une base SQLite locale `projeta_dev.db`. Pour PostgreSQL, définir la variable `DATABASE_URL` avant le démarrage.

## Endpoints principaux

- `GET /health` : état de l'API.
- `GET /api/v1/projects` et `POST /api/v1/projects` : portefeuille et création.
- `GET /api/v1/projects/{id}/diagnostic`, `PUT /api/v1/projects/{id}/diagnostic` : diagnostic, besoins et parties prenantes.
- `POST /api/v1/projects/{id}/diagnostic/validate` : validation humaine du diagnostic.
- `GET /api/v1/projects/{id}/objectives` : objectifs.
- `GET /api/v1/projects/{id}/results` et `POST /api/v1/projects/{id}/results` : résultats attendus.
- `GET /api/v1/projects/{id}/logframe` et `POST /api/v1/projects/{id}/logframe` : matrice du cadre logique.
- `GET /api/v1/projects/{id}/tasks`, `POST /api/v1/projects/{id}/tasks` : tâches et décomposition WBS.
- `GET /api/v1/projects/{id}/dependencies`, `POST /api/v1/projects/{id}/dependencies` : dépendances entre tâches.
- `GET /api/v1/projects/{id}/gantt` : synthèse du calendrier Gantt.
- `GET /api/v1/projects/{id}/budget` : lignes, sources de financement, dépenses et totaux par devise.
- `POST /api/v1/projects/{id}/budget/lines` : créer une ligne budgétaire.
- `POST /api/v1/projects/{id}/budget/funding-sources` : enregistrer une source de financement.
- `POST /api/v1/projects/{id}/budget/expenditures` : saisir une dépense non vérifiée.
- `POST /api/v1/budget/lines/{id}/validate` : valider une ligne budgétaire par un rôle habilité.
- `POST /api/v1/budget/expenditures/{id}/review` : vérifier ou rejeter une dépense.
- `GET /api/v1/projects/{id}/monitoring` : tableau de bord des indicateurs et observations.
- `POST /api/v1/projects/{id}/monitoring/indicators` : créer un indicateur lié à un résultat ou au cadre logique.
- `POST /api/v1/monitoring/indicators/{id}/validate` : valider un indicateur.
- `POST /api/v1/projects/{id}/monitoring/indicators/{indicator_id}/observations` : enregistrer une valeur observée.
- `POST /api/v1/monitoring/observations/{id}/review` : vérifier ou rejeter une observation.
- Les routes activités, indicateurs, observations, risques et audit sont documentées dans OpenAPI.

Documentation interactive : `http://localhost:8000/docs`.

## Budget et fiabilité financière

Les nouveaux montants sont stockés avec le type décimal SQL `NUMERIC`, pas en virgule flottante. Les montants sont conservés par devise et les dépenses non vérifiées ne sont pas incluses dans le total des dépenses vérifiées. Une dépense reste soumise à une revue humaine ; l'IA ne valide aucune dépense ni aucun financement.

## Suivi-évaluation et qualité des données

Les indicateurs sont rattachés au projet et peuvent être liés à un résultat ou à une ligne du cadre logique. Chaque observation comporte une période et une référence de vérification. Les valeurs sont stockées en `NUMERIC`; elles restent non vérifiées tant qu'un utilisateur habilité ne les a pas examinées. Seules les observations vérifiées alimentent la dernière valeur observée et le calcul de progression. Le taux de progression est calculé à partir de la valeur de référence, de la cible et du sens attendu; il n'est pas plafonné automatiquement à 100 %.

## Règles de sécurité et limites

Les routes métier vérifient l'appartenance du projet à l'organisation de l'utilisateur. Les écritures sont réservées aux rôles autorisés et journalisées. Les données de diagnostic, du cadre logique et les dépenses restent soumises à validation humaine.

Cette application demeure un prototype en développement, pas une version de production. Le stockage documentaire sécurisé, l'extraction/OCR, les exports professionnels, les tests E2E, la revue de sécurité et la préparation de sauvegardes doivent être achevés avant un pilote institutionnel. Ne pas déposer de documents confidentiels dans une instance non homologuée.
