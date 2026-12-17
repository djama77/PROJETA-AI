# PROJETA-AI V2 — API métier initiale

Cette branche ajoute les premières ressources persistantes de gestion de projets publics : objectifs, activités, lignes budgétaires, indicateurs, observations, risques, propositions IA et journal d'événements.

## Démarrage

Depuis `backend` :

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

La base SQLite locale est utilisée par défaut. Définir `DATABASE_URL` pour PostgreSQL. Documentation API : `/docs`.

## Endpoints ajoutés

- `GET /api/v1/projects/{id}/objectives`, `POST /api/v1/objectives`
- `GET /api/v1/projects/{id}/activities`, `POST /api/v1/activities`
- `GET /api/v1/projects/{id}/budget`, `POST /api/v1/budget-lines`
- `GET /api/v1/projects/{id}/indicators`, `POST /api/v1/indicators`
- `POST /api/v1/indicator-observations`
- `GET /api/v1/projects/{id}/risks`, `POST /api/v1/risks`
- `POST /api/v1/ai/proposals`, `POST /api/v1/ai/proposals/{id}/review`
- `GET /api/v1/projects/{id}/audit`

## Limites importantes

Cette livraison est un socle de développement, pas une mise en production. L'authentification, les rôles et l'isolation multi-institutions ne sont pas encore implémentés. Les endpoints ne doivent pas être exposés à des utilisateurs réels ni à des données sensibles avant l'achèvement de ces contrôles. Les propositions IA sont enregistrées et soumises à revue humaine ; aucun fournisseur IA n'est appelé et aucune proposition n'est appliquée automatiquement. Les rapports DOCX/XLSX/PDF, stockage documentaire sécurisé et interface métier complète restent à réaliser.
