# État d'implémentation PROJETA-AI V2

**Branche :** `feat/projeta-v2-implementation`  
**Nature :** première tranche applicative de fondation, non destinée à la production.

## Fonctions ajoutées dans cette branche

- Modèles persistants SQLAlchemy pour objectifs, activités, lignes budgétaires, indicateurs, observations, risques, propositions IA et événements d'audit.
- API de création et consultation des objectifs, activités, budgets, indicateurs et risques.
- Calcul du total budgétaire estimatif par devise à partir des quantités et coûts unitaires.
- Calcul d'un indice de criticité des risques (probabilité × impact).
- API de création d'une proposition IA et de revue humaine acceptée / rejetée.
- Tableau de bord projet agrégé à partir des enregistrements existants.
- Journal d'événements associé au projet.
- Premier test unitaire du regroupement budgétaire.

## Endpoints métier

| Méthode | Route | Fonction |
|---|---|---|
| GET | `/api/v1/projects/{id}/objectives` | Lister objectifs |
| POST | `/api/v1/objectives` | Créer objectif |
| GET | `/api/v1/projects/{id}/activities` | Lister activités |
| POST | `/api/v1/activities` | Créer activité |
| GET | `/api/v1/projects/{id}/budget` | Consulter budget estimatif |
| POST | `/api/v1/budget-lines` | Ajouter ligne budgétaire |
| GET | `/api/v1/projects/{id}/indicators` | Lister indicateurs |
| POST | `/api/v1/indicators` | Créer indicateur |
| POST | `/api/v1/indicator-observations` | Enregistrer observation |
| GET | `/api/v1/projects/{id}/risks` | Lister risques |
| POST | `/api/v1/risks` | Créer risque |
| POST | `/api/v1/ai/proposals` | Enregistrer proposition IA en attente |
| POST | `/api/v1/ai/proposals/{id}/review` | Décision humaine sur proposition |
| GET | `/api/v1/projects/{id}/audit` | Consulter journal |
| GET | `/api/v1/projects/{id}/dashboard` | Synthèse projet |

## Contrôles encore nécessaires avant tout usage réel

Cette branche n'achève pas l'ensemble du cahier des charges V2. En particulier :
- Authentification, rôles, permissions et cloisonnement institutionnel.
- Migrations Alembic et stratégie de migration des bases déjà existantes.
- Stockage sécurisé, téléversement et extraction documentaire.
- Édition complète, suppression logique, versionnage et workflows métier des ressources.
- Suivi des dépenses réelles et rapprochement financier.
- Rapports DOCX/XLSX/PDF.
- Interface frontend connectée à l'API pour chaque module.
- Fournisseur IA réel, gestion des secrets, traçabilité des sources et garde-fous.
- Tests d'intégration, tests d'autorisations, tests end-to-end et audit de sécurité.

**Avertissement :** l'API de cette tranche n'est pas protégée par une authentification. Ne pas l'exposer sur Internet, ne pas utiliser de données personnelles ou confidentielles et ne pas la déployer en production. La validation humaine des propositions IA est représentée par le workflow d'acceptation / rejet, mais les droits du validateur ne sont pas encore garantis par un système d'identité.

## Vérification

Les fichiers ont été écrits sur une branche dédiée. Les tests n'ont pas été exécutés dans un environnement de build de ce dépôt pendant cette intervention. Le statut des vérifications doit être établi par la CI avant toute fusion.
