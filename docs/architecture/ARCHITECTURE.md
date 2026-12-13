# Architecture cible – PROJETA AI

## 1. État actuel

Le dépôt est en phase de cadrage. L'architecture ci-dessous est une proposition de travail, pas une architecture déjà déployée. Les choix définitifs seront confirmés avant le développement applicatif.

## 2. Vue d'ensemble envisagée

Architecture web séparant :
- une interface utilisateur ;
- une API backend ;
- une couche de services métier ;
- une base de données ;
- un stockage documentaire ;
- un service d'analyse et d'assistance par IA ;
- une chaîne d'export des livrables.

## 3. Technologies candidates

| Couche | Proposition initiale | Rôle |
|---|---|---|
| Frontend | React / Next.js et TypeScript | Interface web et parcours guidé |
| Backend | Python et FastAPI | API, règles métier et orchestration |
| Données | PostgreSQL | Comptes, projets, activités, budgets et indicateurs |
| Recherche documentaire | pgvector, à évaluer | Recherche sémantique dans les documents |
| Extraction | PyMuPDF, python-docx, openpyxl | Lecture des formats documentaires |
| IA | API de modèle ou modèle local | Assistance rédactionnelle et analyse contrôlée |
| Orchestration IA | LangGraph ou équivalent | Enchaînement des étapes et agents spécialisés |
| Documents | python-docx, openpyxl | Génération Word et Excel |
| Déploiement | Docker | Environnements reproductibles |
| Tests | Pytest et outils frontend adaptés | Vérification automatisée |

Ces technologies sont indicatives. Les dépendances, coûts, contraintes d'hébergement et exigences de confidentialité devront être évalués.

## 4. Modules métier

1. Gestion des utilisateurs et des espaces de travail.
2. Gestion des projets et de leurs versions.
3. Bibliothèque documentaire et indexation.
4. Diagnostic et analyse des besoins.
5. Parties prenantes et analyse SWOT.
6. Objectifs, résultats et cadre logique.
7. WBS/SDP, tâches, dépendances et calendrier.
8. Budget, ressources et hypothèses de coûts.
9. Risques, gouvernance et responsabilités.
10. Suivi-évaluation et tableaux de bord.
11. Génération et export de documents.
12. Contrôle de cohérence et journal de validation.

## 5. Modèle de données conceptuel

Entités candidates :
- User, Workspace, Project, ProjectVersion ;
- SourceDocument, DocumentPassage, ExtractedFact ;
- Stakeholder, Problem, Need ;
- Objective, ExpectedResult, Activity, Task, Deliverable ;
- Indicator, VerificationSource, Assumption ;
- Resource, BudgetLine, Risk, Mitigation ;
- Milestone, Responsibility, ValidationLog.

Chaque information extraite devra conserver sa provenance : document, page ou section lorsque disponible, date et statut de vérification.

## 6. Fiabilité documentaire et IA

Le système devra :
- distinguer les faits sourcés, hypothèses, estimations et propositions ;
- afficher les références des documents utilisés ;
- signaler les informations absentes ou contradictoires ;
- ne jamais inventer de statistiques, citations, auteurs ou références ;
- demander une validation humaine avant de considérer une donnée comme confirmée ;
- conserver un historique des modifications et validations.

## 7. Sécurité

- Ne jamais versionner de clés API, mots de passe ou jetons.
- Utiliser des variables d'environnement et un fichier `.env.example`.
- Protéger les documents importés et contrôler les droits d'accès.
- Prévoir sauvegardes, journalisation et politique de conservation.
- Utiliser des données fictives ou anonymisées dans les exemples et tests.

## 8. Décisions restant à prendre

- Choix final du fournisseur ou modèle IA.
- Hébergement et stockage des documents.
- Authentification et gestion des rôles.
- Politique de conservation et suppression des données.
- Licence du dépôt.
- Priorités fonctionnelles exactes du MVP.
