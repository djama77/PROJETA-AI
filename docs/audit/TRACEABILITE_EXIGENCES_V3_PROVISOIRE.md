# Traçabilité des exigences — PROJETA-AI

**Statut : provisoire.** Cette matrice est construite à partir des cahiers des charges Markdown initial et V2, de l'architecture, de la roadmap et du code réel des lots. Le DOCX V3 est identifié à la racine du dépôt, mais son contenu intégral n'a pas pu être extrait en texte lisible. Les IDs ci-dessous sont internes et ne sont pas présentés comme les numéros de paragraphes du Word.

## Règle de conformité

Une exigence est considérée comme livrée seulement si elle possède : un ID V3 confirmé, un fichier d'implémentation, un test automatisé, une CI verte sur le SHA exact et une recette métier. La présence d'un écran ou d'une CI verte isolée ne suffit pas.

## Matrice de traçabilité technique

| ID interne | Exigence | Fichiers d'implémentation | Tests/preuves | État |
|---|---|---|---|---|
| PROJ-01 | Création, référence et version du projet | `backend/app/routers/projects.py`, `backend/app/models.py`, `app/api/projects/route.ts` | `backend/tests/test_tenancy_api.py`, `test_project_workflow_e2e.py` | Présent |
| PROJ-02 | Portefeuille, recherche et filtres | `backend/app/routers/projects.py`, `app/api/projects/portfolio/route.ts` | `test_tenancy_api.py` | À compléter pour pagination/tri |
| PROJ-03 | Cycle de vie et transitions validées | `backend/app/routers/projects.py` | `test_project_workflow_e2e.py`, `test_tenancy_api.py` | Transition testée |
| SEC-01 | Authentification et sessions | `backend/app/routers/auth.py`, `backend/app/security.py`, `app/api/auth/*/route.ts` | `test_security.py` | Présent |
| SEC-02 | Rôles et moindre privilège | `backend/app/security.py`, routers métier | `test_security.py`, `test_budget_api.py`, `test_monitoring_api.py` | Couverture partielle |
| SEC-03 | Cloisonnement organisation/projet | Tous les routers métier | `test_tenancy_api.py`, `test_relationship_integrity.py`, `test_monitoring_api.py` | À étendre à tous les endpoints |
| DOC-01 | Import, extraction, indexation et provenance des documents | Services documentaires à inventorier | Pas de recette documentaire exhaustive identifiée | À vérifier/développer |
| DIAG-01 | Contexte territorial, institutionnel et problème central | `diagnostic_models.py`, `routers/diagnostic.py`, `app/projects/[id]/diagnostic/page.tsx` | `test_diagnostic_api.py`, `test_project_workflow_e2e.py` | Présent |
| DIAG-02 | Causes, effets, SWOT, contraintes et opportunités | Mêmes fichiers diagnostic | `test_diagnostic_api.py` | Champs présents, recette métier restante |
| DIAG-03 | Besoins priorisés et preuves | `diagnostic_models.py`, `diagnostic_schemas.py`, `routers/diagnostic.py` | `test_diagnostic_api.py` | Présent, priorisation avancée à valider |
| DIAG-04 | Parties prenantes et stratégie d'engagement | Mêmes fichiers diagnostic | `test_diagnostic_api.py` | Présent, recette métier restante |
| LOG-01 | Objectifs, résultats et liens au projet | `domain_models.py`, `results_models.py`, `routers/domain.py`, `routers/results.py` | `test_results_logframe_api.py`, `test_project_workflow_e2e.py` | Présent |
| LOG-02 | Cadre logique, indicateurs, vérification et hypothèses | `results_models.py`, `results_schemas.py`, `routers/results.py` | `test_results_logframe_api.py` | Présent, cohérence globale à renforcer |
| PLAN-01 | WBS et tâches hiérarchiques | `planning_models.py`, `planning_schemas.py`, `routers/planning.py`, `app/projects/[id]/planning/page.tsx` | `test_planning_api.py` | Présent |
| PLAN-02 | Dépendances FS/SS/FF/SF, lag et absence de cycles | `routers/planning.py`, `planning_models.py` | `test_planning_api.py` | Contrôles présents |
| PLAN-03 | Calendrier Gantt et dates cohérentes | `routers/planning.py` | `test_planning_api.py` | Présent |
| PLAN-04 | Chemin critique et marges | `backend/app/routers/planning.py` | `test_planning_api.py::test_gantt_calculates_critical_path_and_slack` | CPM ajouté, recette experte restante |
| BUD-01 | Lignes budgétaires, coûts unitaires et devises | `budget_models.py`, `budget_schemas.py`, `routers/budget.py`, `app/projects/[id]/budget/page.tsx` | `test_budget_api.py` | Présent |
| BUD-02 | Financements attendus et acquis | `budget_models.py`, `routers/budget.py` | `test_budget_api.py` | Présent |
| BUD-03 | Dépenses et contrôle des pièces | `budget_models.py`, `routers/budget.py` | `test_budget_api.py` | Présent |
| BUD-04 | Écarts budgétaires et taux d'exécution | `backend/app/routers/budget.py` | `test_budget_api.py::test_budget_variance_excludes_unverified_and_rejected_expenditures` | Calcul ajouté et testé |
| ME-01 | Baseline, cible, unité, fréquence et source indicateur | `monitoring_models.py`, `monitoring_schemas.py`, `routers/monitoring.py` | `test_monitoring_api.py` | Présent |
| ME-02 | Observations et validation humaine | `routers/monitoring.py` | `test_monitoring_api.py` | Présent |
| ME-03 | Progression pour indicateurs croissants/décroissants | `routers/monitoring.py` | `test_monitoring_api.py::test_decreasing_indicator_progress_uses_correct_direction` | Présent |
| ME-04 | Désagrégation des observations | `monitoring_models.py`, `monitoring_schemas.py`, `routers/monitoring.py`, migration `20261226_0007_monitoring.py` | `test_monitoring_api.py::test_disaggregated_observation_is_persisted_and_returned` | Stockage/restitution ajoutés; agrégations croisées à faire |
| DB-01 | Migrations versionnées et reproductibles | `backend/alembic/env.py`, migrations 0001 à 0007 | CI PostgreSQL : `alembic upgrade head` et `alembic current` | Validation en cours |
| E2E-01 | Parcours complet de conception jusqu'au suivi vérifié | Routers projets, diagnostic, résultats, planning, budget, monitoring | `backend/tests/test_project_workflow_e2e.py` | Test intégré ajouté |
| QA-01 | Tests backend, typecheck et build frontend | `.github/workflows/ci.yml`, `package.json` | GitHub Actions | À confirmer sur SHA final |
| AI-01 | IA sourcée, faits/hypothèses/estimations/propositions séparés | Services IA et documentaire à inventorier | Pas de test de fidélité documentaire identifié | À compléter |
| RISK-01 | Registre des risques, criticité, mesures et responsables | `domain_models.py` contient un ancien modèle; route dédiée à vérifier | Pas de recette dédiée identifiée | À consolider |
| GOV-01 | Gouvernance, responsabilités et RACI | À inventorier dans le code | Pas de test RACI identifié | À développer/vérifier |
| DOC-02 | Exports Word, Excel, PDF et rapports | Services de génération à inventorier | Pas de recette E2E identifiée | À compléter |

## Recettes fonctionnelles à appliquer

### Lot 4 — Diagnostic
- Refuser la validation si contexte ou problème central manque.
- Vérifier la persistance du diagnostic, des besoins et des acteurs.
- Tester l'isolation inter-organisation et l'historique de validation.
- Vérifier que chaque besoin prioritaire dispose d'une justification ou d'une preuve.

### Lot 5 — Objectifs et cadre logique
- Vérifier les liens objectif → résultat → ligne du cadre logique.
- Refuser les rattachements provenant d'un autre projet.
- Contrôler les niveaux impact / effet / produit / activité.
- Signaler les résultats orphelins et indicateurs sans source de vérification.

### Lot 6 — WBS/Gantt
- Tester FS, SS, FF et SF, les décalages et les cycles.
- Calculer dates au plus tôt/au plus tard, marges et chemin critique.
- Signaler les tâches sans durée; ne pas inventer une durée.
- Ajouter baseline, jalons et comparaison prévision/réalisation.

### Lot 7 — Budget
- Calculer les montants avec décimales exactes.
- Séparer financements attendus/acquis et dépenses déclarées/vérifiées/rejetées.
- Calculer écarts et taux d'exécution par devise.
- Ajouter les versions budgétaires, l'évolution par période et les coûts par activité.
- Refuser les rattachements à une activité ou source d'un autre projet.

### Lot 8 — Suivi-évaluation
- Vérifier définition, unité, baseline, cible, direction, fréquence et source.
- Ne calculer la progression qu'avec les observations vérifiées.
- Enregistrer les ventilations (sexe, territoire, catégorie) et restituer les sous-valeurs.
- Ajouter tableaux croisés et contrôles de sous-totaux lorsque la nature de l'indicateur le permet.
- Tester les droits de saisie, validation et revue.

## PostgreSQL et parcours intégré

Le workflow CI a été renforcé avec PostgreSQL 16. Il démarre une base de test, applique toutes les migrations avec Alembic, confirme la révision courante puis exécute les tests backend. Un test d'intégration couvre désormais : création de projet → diagnostic validé → objectif/résultat/cadre logique → WBS et chemin critique → budget et dépense vérifiée → indicateur, observation ventilée et vérification.

Le résultat doit être confirmé sur le SHA final de la branche; les exécutions de commits intermédiaires ne certifient pas la dernière version.

## Réserve documentaire à lever

Le document Word V3 doit être fourni dans un format lisible (DOCX téléversé dans la conversation ou PDF). Il faudra alors :
1. relever chaque exigence et sa section/page exacte ;
2. relier chaque exigence à un ID interne ci-dessus ;
3. compléter les fichiers et tests correspondants ;
4. faire valider les critères d'acceptation par le responsable métier.

**Conclusion :** la matrice est une base de traçabilité technique. Elle ne constitue pas encore une attestation de conformité intégrale au Word V3.


## Résultat de recette automatisée — 26 décembre 2026

La branche `feat/lot8-monitoring-postgres` a été contrôlée sur le commit `94100abde30bf487eafde0c36a971bb2036d3815` :

- PostgreSQL 16 : démarrage du service et connexion réussis.
- Alembic : migrations 0001 à 0007 appliquées avec succès.
- Révision Alembic courante : `20261226_0007`.
- Pytest : **73 tests réussis**, 0 échec.
- TypeScript : réussi.
- Build Next.js : réussi.
- Workflow GitHub Actions : réussi.

Le test intégré avait initialement révélé une collision entre l'ancienne route budget du module domaine et la route budgétaire détaillée. L'ordre d'enregistrement des routers a été corrigé, puis le test intégré a réussi.

Ces résultats démontrent le passage des contrôles automatisés sur le SHA indiqué. Ils ne remplacent pas la recette métier ni le rapprochement exhaustif au document Word V3.


## Mise à jour de recette — 26 décembre 2026

La branche `feat/lot8-monitoring-postgres` est associée à la PR #19, basée sur `feat/lot7-budget-financing`. Le run CI du SHA `94100abde30bf487eafde0c36a971bb2036d3815` est terminé avec succès :
- PostgreSQL 16 démarré comme service CI ;
- migrations Alembic 0001 à 0007 appliquées sans erreur ;
- révision Alembic courante confirmée ;
- tests backend : **73 réussis, 3 avertissements** ;
- frontend : typecheck et build réussis.

La PR #17 précédente a été fermée sans fusion. La PR #19 la remplace. La branche principale reste inchangée au SHA `50b246335f135a5a5f6d9f8ea3d65a298cf3c881`.

Les PR des lots 4, 5, 6 et 7 disposent également d'exécutions CI réussies sur leurs SHA de branche actuels respectifs. Ces succès CI attestent de la compilation et des tests automatisés disponibles, mais ne remplacent pas la recette métier ni la validation exhaustive contre le DOCX V3.
