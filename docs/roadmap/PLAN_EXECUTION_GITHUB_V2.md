# Plan d'exécution GitHub — PROJETA-AI V2

**Version :** 2.0  
**Base de référence :** `main` au commit `580a71bb7ba36e72efe0afdfc05a0419b3ec5cc0`  
**Branche de cadrage :** `docs/projeta-v2-cadrage-plan`  
**Règle :** ne jamais modifier ni fusionner dans `main` sans validation explicite.

---

## 1. Objectif du plan

Transformer progressivement le prototype PROJETA-AI en une plateforme de gestion du portefeuille et du cycle de vie des projets publics. Les lots sont séquencés pour construire d'abord le socle sécurisé et les données métier, puis les modules de gestion, les tableaux de bord et l'IA.

Le plan est un ordre d'exécution proposé. Les durées seront estimées après découpage des issues et confirmation des décisions institutionnelles.

## 2. État de départ constaté

Au commit de référence :
- Frontend Next.js 15 / React 19 / TypeScript.
- Interface de tableau de bord avec projets de démonstration stockés en mémoire navigateur.
- Bibliothèque documentaire de démonstration : métadonnées en session, sans extraction ni stockage serveur.
- Backend FastAPI / SQLAlchemy.
- API CRUD initiale pour Project.
- Base SQLite par défaut ; PostgreSQL possible via `DATABASE_URL`.
- Création des tables au démarrage via `create_all`, à remplacer par des migrations avant un usage partagé.
- Pas d'authentification ni d'autorisations métier.
- Pas de modèles portefeuille, budget, indicateurs, activités, risques ou workflow de validation.
- IA non configurée.
- Tests automatisés non identifiés dans l'arborescence consultée.

Le prototype ne doit pas être présenté comme un outil opérationnel de gestion publique avant réalisation des contrôles et fonctions décrits dans le cahier des charges V2.

## 3. Règles Git obligatoires

1. Conserver `main` comme branche stable.
2. Partir du commit de référence vérifié pour chaque nouvelle branche de lot, ou de la dernière branche intégrée après validation.
3. Utiliser une branche courte et dédiée : `feat/<lot>-<nom>`, `fix/<nom>` ou `docs/<nom>`.
4. Ne pas développer plusieurs lots interdépendants en parallèle.
5. Ne pas pousser de secrets, données réelles ou documents confidentiels.
6. Chaque lot doit inclure tests, documentation et critères de recette.
7. Ouvrir une Pull Request vers `main` avec résumé, captures si utiles, tests exécutés, limites et risques.
8. La PR reste en attente jusqu'à validation explicite.
9. Ne pas activer d'auto-merge et ne pas fusionner automatiquement.
10. Après validation, fusionner uniquement le lot accepté ; vérifier ensuite le commit de `main`.

## 4. Structure cible proposée

```text
app/
  (auth)/
  dashboard/
  portfolio/
  projects/
  projects/[projectId]/
  documents/
  reports/
  settings/
  components/
  lib/
backend/
  app/
    api/
    core/
    models/
    schemas/
    services/
    repositories/
    routers/
    permissions/
    ai/
    reports/
  alembic/
  tests/
docs/
  cahier-des-charges/
  architecture/
  roadmap/
  decisions/
```

Cette arborescence est une cible indicative. Les fichiers actuels ne doivent pas être déplacés massivement avant qu'une tâche précise et un test de non-régression le justifient.

## 5. Lots de réalisation

### LOT 0 — Cadrage, qualité et décisions techniques

**But :** verrouiller les spécifications et rendre le dépôt prêt à évoluer.

Fichiers / zones :
- `docs/cahier-des-charges/CAHIER_DES_CHARGES_V2.md`
- `docs/roadmap/PLAN_EXECUTION_GITHUB_V2.md`
- `docs/architecture/ARCHITECTURE.md`
- `README.md`
- `CONTRIBUTING.md`
- configuration CI à créer, par exemple `.github/workflows/ci.yml`.

Tâches :
- Valider le périmètre public et les exclusions.
- Définir les décisions institutionnelles ouvertes.
- Formaliser les conventions de code et stratégie de tests.
- Ajouter CI pour vérification TypeScript, build frontend, tests backend et lint.
- Vérifier les scripts npm ; corriger le script lint selon la version Next.js retenue.
- Définir une politique de gestion des secrets et des dépendances.

Critères :
- Cahier des charges et plan validés.
- CI exécutable et résultat visible.
- Aucun secret dans le dépôt.
- Aucun changement de fonctionnalité métier dans ce lot.

### LOT 1 — Socle backend, base de données et migrations

**Branche suggérée :** `feat/lot-01-backend-foundation`

Fichiers concernés :
- `backend/app/database.py`
- `backend/app/main.py`
- `backend/app/models.py` ou futurs modules `models/`
- `backend/requirements.txt`
- `backend/alembic.ini` et `backend/alembic/` à créer
- `backend/tests/` à créer
- `.env.example`.

Tâches :
- Mettre en place Alembic et une première migration.
- Supprimer la dépendance à `Base.metadata.create_all` en environnement normal.
- Définir les configurations dev/test/prod.
- Ajouter gestion centralisée des erreurs, logs et paramètres.
- Ajouter tests API et tests de connexion DB.
- Garder SQLite pour tests isolés et PostgreSQL pour intégration.

Critères :
- Une base vide peut être initialisée par migrations.
- Les migrations montée / retour sont testées.
- L'application démarre en environnement documenté.
- Aucun secret réel n'est versionné.

### LOT 2 — Authentification, organisations et autorisations

**Branche suggérée :** `feat/lot-02-auth-rbac`

Fichiers / zones :
- `backend/app/core/security.py`
- `backend/app/models/` : User, Organization, OrganizationalUnit, Role, Permission, Membership
- `backend/app/permissions/`
- `backend/app/routers/auth.py`, `users.py`, `organizations.py`
- `backend/app/schemas/`
- `backend/tests/test_auth.py`, `test_permissions.py`
- frontend `app/(auth)/`, `app/settings/`, `app/lib/api.ts`.

Tâches :
- Authentification et gestion de session sécurisées.
- Gestion des comptes, organisations et unités.
- Rôles initiaux : administrateur institutionnel, responsable portefeuille, chef de projet, financier, suivi-évaluation, contributeur, lecteur/auditeur.
- Contrôles d'accès côté serveur sur chaque endpoint.
- Tests d'isolation entre organisations et projets.
- Prévoir procédure de réinitialisation d'accès conforme à la politique retenue.

Critères :
- Un utilisateur non authentifié ne peut consulter aucune donnée protégée.
- Un utilisateur ne peut lire ou modifier que les ressources de son périmètre.
- Les tests couvrent les accès autorisés et interdits.
- Les droits ne reposent jamais uniquement sur le masquage d'un bouton frontend.

### LOT 3 — Portefeuille public et cycle de vie des projets

**Branche suggérée :** `feat/lot-03-public-portfolio`

Fichiers / zones :
- modèles Portfolio, Program, Project, ProjectVersion, ProjectLocation.
- `backend/app/routers/portfolios.py`, `projects.py`.
- services de cycle de vie et validation.
- schémas Pydantic, migrations et tests.
- frontend `app/portfolio/`, `app/projects/`, `app/projects/[projectId]/`.

Tâches :
- Remplacer les exemples locaux par des données via API.
- CRUD projets avec identifiant stable.
- Classement par institution, secteur, programme et territoire.
- Filtres, recherche, pagination et export simple.
- États de cycle de vie et transitions contrôlées.
- Historique des versions et motifs de changement.
- Prévenir suppression accidentelle des projets approuvés.

Critères :
- Les projets persistent en base.
- Les filtres renvoient des résultats exacts.
- Les transitions interdites sont rejetées côté serveur.
- Les utilisateurs ne voient que leur portefeuille autorisé.

### LOT 4 — Documents, diagnostic et preuves documentaires

**Branche suggérée :** `feat/lot-04-document-management`

Fichiers / zones :
- modèles SourceDocument, DocumentVersion, ExtractedPassage, EvidenceReference.
- `backend/app/services/document_storage.py`, `document_extraction.py`.
- `backend/app/routers/documents.py`.
- stockage privé et configuration.
- frontend `app/documents/`.
- tests de formats, permissions, taille et accès.

Tâches :
- Téléversement contrôlé, stockage non public et métadonnées.
- Contrôle extension, type réel, taille et nom de fichier.
- Empreinte de fichier et versionnage.
- Extraction texte PDF/DOCX/XLSX/PPTX selon bibliothèques validées.
- Provenance page / feuille / section.
- Association aux projets et recherche.
- Préparer diagnostic et analyse des parties prenantes.

Critères :
- Les fichiers ne sont pas accessibles par URL publique non autorisée.
- Les fichiers invalides ou trop volumineux sont rejetés.
- Les extraits sont reliés au fichier et à leur emplacement source.
- Les tests vérifient les autorisations et cas d'erreur.

### LOT 5 — Cadre logique, objectifs et résultats

**Branche suggérée :** `feat/lot-05-logical-framework`

Fichiers / zones :
- modèles Objective, Outcome, Output, LogicalFramework, Assumption.
- services de cohérence du cadre logique.
- routes et schémas associés.
- frontend `app/projects/[projectId]/framework/`.
- tests de liens et règles métier.

Tâches :
- Objectifs globaux et spécifiques.
- Résultats / produits et hypothèses.
- Cadre logique structuré.
- Liens objectifs-résultats-activités.
- Indicateurs associés aux niveaux appropriés.
- Contrôle de complétude et cohérence.

Critères :
- Le cadre logique est sauvegardé et versionné.
- Les relations orphelines sont signalées.
- Les propositions non validées restent en brouillon.
- Les contrôles sont couverts par des tests.

### LOT 6 — Planification opérationnelle et WBS / Gantt

**Branche suggérée :** `feat/lot-06-planning-gantt`

Fichiers / zones :
- modèles Activity, Task, Deliverable, Milestone, Dependency, ResponsibilityAssignment.
- service de planification et détection de conflits.
- routes activités / tâches / jalons.
- frontend planning, WBS et Gantt.
- tests de dates, dépendances et permissions.

Tâches :
- Découpage hiérarchique et codes WBS.
- Responsables, durées, dates et livrables.
- Dépendances et jalons.
- Vues liste et calendrier ; Gantt après validation de la bibliothèque.
- Baseline approuvée et calendrier actualisé.
- Alertes de retard et historique.

Critères :
- Les dépendances invalides ou cycliques sont refusées.
- Les dates et durées sont cohérentes.
- Le calendrier initial est conservé après révision.
- Les retards sont calculés selon une règle documentée.

### LOT 7 — Budget, financement et dépenses

**Branche suggérée :** `feat/lot-07-budget-finance`

Fichiers / zones :
- modèles Budget, BudgetLine, FundingSource, Commitment, Expenditure, BudgetRevision.
- service de calcul financier.
- routes budget / dépenses.
- frontend budget.
- tests unitaires des formules et permissions.

Tâches :
- Lignes budgétaires liées aux activités.
- Quantité × coût unitaire, devise et période.
- Sources de financement et gap.
- Budget initial et révisions approuvées.
- Engagements et dépenses réelles selon vocabulaire institutionnel validé.
- Comparaison prévisionnel / réalisé et taux d'exécution.
- Import de données financières uniquement après définition du modèle et contrôle.

Critères :
- Les montants calculés sont exacts selon les règles définies.
- Les révisions n'écrasent pas l'historique.
- Seuls les rôles habilités peuvent saisir ou valider les données financières.
- L'IA ne peut ni créer une dépense officielle ni approuver un paiement.

### LOT 8 — Indicateurs, suivi-évaluation et risques

**Branche suggérée :** `feat/lot-08-monitoring-risks`

Fichiers / zones :
- modèles Indicator, IndicatorTarget, IndicatorObservation, VerificationSource.
- modèles Risk, Issue, MitigationAction, CorrectiveAction.
- services de calcul, validation et agrégation.
- routes et frontend suivi-évaluation / risques.
- tests de valeurs, formules, historiques et accès.

Tâches :
- Références, cibles, observations et fréquences.
- Sources de vérification et responsables.
- Historique des valeurs et corrections.
- Suivi physique des activités et livrables.
- Registre des risques et matrice probabilité / impact.
- Mesures correctives, échéances et propriétaires.
- Alertes de données manquantes, obsolètes ou atypiques.

Critères :
- Chaque observation conserve date, source et auteur.
- Les calculs utilisent des formules explicites.
- Une correction ne détruit pas la valeur précédente.
- Les risques proposés par IA restent non confirmés jusqu'à validation.

### LOT 9 — Tableaux de bord et rapports

**Branche suggérée :** `feat/lot-09-dashboards-reporting`

Fichiers / zones :
- services d'agrégation et indicateurs de portefeuille.
- routes `dashboard` et `reports`.
- modèles Report et définitions de tableau de bord.
- frontend `app/dashboard/`, `app/reports/`.
- services export DOCX/XLSX/PDF.
- tests d'agrégation et d'exports.

Tâches :
- Dashboard projet, institution et portefeuille.
- Filtres temporels et territoriaux.
- Date de fraîcheur et définitions des KPI.
- Rapports périodiques et notes de synthèse.
- Exports Word, Excel et PDF.
- Historique des rapports générés et statut de validation.

Critères :
- Les agrégations correspondent aux données source.
- Les droits d'accès sont appliqués aux agrégats.
- Les rapports indiquent période et date de génération.
- Les exports ne complètent jamais les champs manquants par des données inventées.

### LOT 10 — Assistant IA transversal et validation humaine

**Branche suggérée :** `feat/lot-10-ai-assistant`

Fichiers / zones :
- `backend/app/ai/provider.py`, `prompts/`, `guardrails.py`, `service.py`.
- modèles AIInteraction, AIProposal, HumanReview.
- endpoints IA et validation.
- composants frontend assistant / prévisualisation / revue.
- tests de permissions, provenance et refus d'action.

Tâches :
- Couche fournisseur IA configurable.
- Contextualisation selon projet et droits utilisateur.
- Analyse documentaire avec citations internes.
- Propositions contextualisées dans chaque module.
- Détection de cohérence et explication.
- Workflow proposer → prévisualiser → corriger → soumettre → valider / rejeter.
- Journalisation du modèle, des références et de la décision humaine.
- Contrôle de coûts, limites et erreurs fournisseur.
- Mode désactivé si aucune configuration IA n'est autorisée.

Critères :
- L'IA ne peut pas écrire dans les champs validés sans action humaine explicite.
- L'IA ne peut pas approuver budget, dépense, cible, rapport ou changement de statut.
- Les références sont vérifiables.
- Les réponses incertaines ou non sourcées sont identifiées.
- Les tests couvrent l'isolation des données et les tentatives d'instruction malveillante dans les documents.

### LOT 11 — Sécurité, recette pilote et mise en service

**Branche suggérée :** `feat/lot-11-pilot-hardening`

Fichiers / zones :
- configuration déploiement et Docker.
- politique de sauvegarde et restauration.
- CI, dépendances, tests de sécurité.
- documentation administrateur et utilisateur.
- scripts de données de démonstration anonymisées.

Tâches :
- Revue des rôles et accès.
- Analyse des dépendances et secrets.
- Tests de charge adaptés au pilote.
- Sauvegarde et restauration.
- Revue des journaux et données personnelles.
- Documentation d'installation, exploitation et incidents.
- Recette fonctionnelle avec utilisateurs pilotes.
- Plan de retour arrière.

Critères :
- Aucun défaut critique ouvert.
- Scénarios de recette acceptés.
- Sauvegarde restaurée avec succès en environnement de test.
- Procédure de support et de mise à jour disponible.
- Autorisation institutionnelle obtenue avant utilisation de données réelles.

## 6. Ordre de dépendance

LOT 0 → LOT 1 → LOT 2 → LOT 3 → LOT 4 → LOT 5 → LOT 6 → LOT 7 → LOT 8 → LOT 9 → LOT 10 → LOT 11.

Certaines tâches documentaires ou de conception peuvent être préparées en parallèle, mais les intégrations métier doivent respecter les dépendances et le modèle de données validé.

## 7. Stratégie de tests

- Tests unitaires : calculs budgétaires, ratios, transitions, criticité des risques.
- Tests API : validation des entrées, erreurs, pagination et permissions.
- Tests d'intégration : base de données, stockage documentaire, génération de rapports.
- Tests frontend : formulaires, navigation, états d'erreur et accessibilité.
- Tests end-to-end : scénarios d'un chef de projet, responsable financier et responsable portefeuille.
- Tests IA : provenance, incertitude, refus d'action non autorisée, séparation proposition / validation.
- Tests de sécurité : accès inter-organisations, accès direct aux documents, secrets et entrées malveillantes.

Chaque PR doit préciser les tests lancés, les résultats et les tests non exécutés.

## 8. Scénarios de recette prioritaires

1. Un administrateur crée une organisation et invite un utilisateur.
2. Un responsable crée un portefeuille et un projet public.
3. Un chef de projet complète une fiche et soumet son diagnostic.
4. Un responsable valide ou rejette un cadre logique.
5. Le chef de projet planifie activités et jalons.
6. Un responsable financier renseigne le budget prévisionnel.
7. Un responsable suivi-évaluation définit un indicateur et enregistre une observation sourcée.
8. Un responsable enregistre un risque et une mesure de réponse.
9. Un décideur consulte le tableau de bord de son périmètre.
10. Un utilisateur génère un rapport qui reprend les valeurs enregistrées.
11. L'assistant IA propose une amélioration ; l'utilisateur la vérifie et l'accepte ou la rejette.
12. Un utilisateur sans autorisation tente d'accéder au projet d'une autre organisation et reçoit un refus.

## 9. Modèle de Pull Request

Chaque PR doit contenir :
- Lot et objectif.
- Résumé des changements.
- Fichiers modifiés.
- Décisions techniques.
- Tests exécutés et résultats.
- Captures ou démonstration si interface.
- Limites connues et risques.
- Critères d'acceptation cochés.
- Confirmation qu'aucun changement n'a été poussé directement sur `main`.

## 10. Règle de validation et de fusion

Le propriétaire du dépôt examine le résultat de chaque lot. Tant que l'approbation explicite n'est pas donnée :
- la PR reste ouverte ;
- aucune fusion n'est effectuée ;
- le lot suivant qui dépend de ce lot n'est pas intégré à `main` ;
- les corrections peuvent être effectuées sur la même branche si elles sont demandées.

**Interdiction :** pas de commit direct sur `main`, pas d'auto-merge, pas de fusion sans accord explicite.

## 11. Première séquence opérationnelle

1. Valider le cahier des charges V2 et ce plan.
2. Créer une issue de cadrage pour les décisions institutionnelles restantes.
3. Mettre en place CI et les conventions de branche.
4. Démarrer le LOT 1 sur une branche dédiée.
5. Tester et présenter la PR du LOT 1.
6. Attendre la validation explicite avant fusion et avant d'engager les lots dépendants.

## 12. Risques de réalisation à surveiller

- Périmètre trop large : protéger le MVP et livrer par lots.
- Règles institutionnelles non définies : ne pas inventer les référentiels et circuits.
- Données sensibles : isoler les organisations et contrôler le stockage.
- IA non fiable : exiger provenance, incertitude et validation humaine.
- Écarts entre budget et réalisations : documenter les formules et les sources.
- Dépendances techniques : verrouiller les versions et exécuter la CI.
- Confusion prototype / produit : afficher clairement les fonctions non développées.

**Fin du plan — aucun lot applicatif n'est démarré par ce document.**
