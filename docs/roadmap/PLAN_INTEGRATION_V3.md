# Plan d'intégration technique — PROJETA AI V3

**Version :** 1.0  
**Référence fonctionnelle :** Cahier des charges PROJETA AI V3.0  
**Branche de travail :** `docs/v3-integration-kickoff`  
**Branche cible :** `main`  
**Statut :** plan de démarrage — aucune fonctionnalité V3 n'est déclarée livrée par ce document.

## 1. Objectif

Transformer progressivement le cahier des charges V3 en lots techniques testables, sans remplacer la pile existante ni écraser les travaux déjà présents dans le dépôt. La V3 constitue la référence fonctionnelle cible ; elle ne signifie pas que les fonctions décrites sont déjà développées.

## 2. Règles de protection du dépôt

1. Ne pas pousser directement sur `main`.
2. Développer chaque lot sur une branche dédiée et ouvrir une Pull Request.
3. Ne jamais fusionner automatiquement une PR.
4. Ne pas supprimer, renommer massivement ou réécrire les modules existants sans nécessité démontrée et tests de non-régression.
5. Conserver les PR de sécurisation déjà ouvertes et respecter leurs dépendances.
6. Ne jamais utiliser de données réelles ou confidentielles dans les tests et exemples.
7. Chaque lot doit inclure migrations, tests, documentation, critères d'acceptation et limites connues.
8. Ne pas connecter un fournisseur IA ni téléverser des documents sensibles avant validation des contrôles d'accès, du stockage et de la politique de confidentialité.

## 3. État de départ et dépendances

Le dépôt comporte déjà une base documentaire et des travaux applicatifs répartis entre `main` et des branches/PR. Les points suivants doivent être traités comme des dépendances bloquantes :

- **PR #4 — sécurité backend :** authentification, rôles, isolation organisationnelle et migrations. Elle doit être revue et validée avant d'exposer de nouveaux endpoints métier.
- **PR #5 — connexion frontend :** connexion/session et raccordement des projets. Elle dépend de la PR #4 et doit être retargetée selon le processus déjà décrit dans sa PR après intégration du socle sécurité.
- **État réel des fonctionnalités :** vérifier branche par branche les composants présents ; ne pas assimiler une maquette, un endpoint isolé ou une proposition IA stockée à une fonction complète en production.

Liens :
- PR #4 : https://github.com/djama77/PROJETA-AI/pull/4
- PR #5 : https://github.com/djama77/PROJETA-AI/pull/5

## 4. Séquencement V3 proposé

| Lot | Domaine | Livrables attendus | Dépendance / condition de passage |
|---|---|---|---|
| 0 | Cadrage V3 et qualité | Référence V3, décisions d'architecture, backlog, CI vérifiée | Démarrage |
| 1 | Identité et sécurité | Authentification, rôles, périmètres organisation/projet, audit | Revue et validation de la PR #4 |
| 2 | Données et cycle de vie | Modèle portefeuille/programmes/projets/versions, migrations, transitions d'état | Lots 1 et 2 frontend stabilisés |
| 3 | Planification | WBS, tâches, jalons, dépendances, calendrier et baseline | Modèle métier validé |
| 4 | Cadre logique et suivi-évaluation | Objectifs, effets, produits, indicateurs, cibles, observations et sources | Modèle de résultats validé |
| 5 | Budget et risques | Budgets versionnés, financement, engagements/dépenses selon règles retenues, risques et mesures | Règles financières approuvées |
| 6 | Documents et rapports | Téléversement sécurisé, extraction, provenance, exports DOCX/XLSX/PDF | Sécurité et stockage privés validés |
| 7 | Moteur IA | Workflows par étapes, artefacts versionnés, sources, quotas, revue humaine | Documents et données métier fiables |
| 8 | Pilote et industrialisation | Tests E2E, sauvegarde/restauration, supervision, documentation et recette | Tous les lots précédents |

## 5. Première tranche à réaliser après sécurisation

La première tranche métier V3 sera le **modèle portefeuille et cycle de vie des projets**. Elle doit commencer par une analyse des modèles et routes déjà présents, puis produire une migration additive et des tests.

### Périmètre initial

- Organisation et périmètre d'accès du projet.
- Portefeuille, programme et projet.
- Identifiant stable du projet.
- Métadonnées essentielles : titre, résumé, secteur, institution porteuse, zone géographique, dates et statut.
- Historique des versions et changements de statut.
- Transitions de statut contrôlées côté serveur.
- Journalisation des opérations sensibles.

### Hors périmètre de cette première tranche

- Gantt complet et chemin critique.
- Saisie de dépenses officielles ou paiement.
- Téléversement et extraction de documents.
- Génération IA autonome.
- Déploiement en production.

### Critères d'acceptation

- Les migrations fonctionnent sur une base vide et sur une base de test existante.
- Les tests prouvent l'isolation entre organisations.
- Les transitions de cycle de vie non autorisées sont refusées côté serveur.
- Les projets approuvés ne sont pas supprimés physiquement par une action métier ordinaire.
- Les changements conservent auteur authentifié, date et motif.
- Les tests backend et frontend concernés passent dans la CI.
- La documentation décrit les limites et la procédure de mise à niveau.

## 6. Décisions à obtenir avant les modules sensibles

Les choix suivants ne doivent pas être inventés par le développement :

- nomenclature officielle des institutions, secteurs, programmes et territoires ;
- états exacts du cycle de vie et autorités de validation ;
- devises, règles d'arrondi, périodes budgétaires et vocabulaire des dépenses ;
- fréquence, désagrégations et règles de calcul des indicateurs ;
- politique de conservation, classification et suppression des documents ;
- hébergement, sauvegarde, localisation et accès aux données ;
- fournisseur IA, éventuel modèle local, budget et règles de transfert de données.

## 7. Definition of Done commune

Un lot n'est considéré comme terminé que si :

- le code est intégré à une branche de lot et présenté dans une PR ;
- les migrations sont reproductibles et testées ;
- les validations métier sont côté serveur ;
- les tests unitaires, d'intégration et d'autorisation pertinents passent ;
- la CI est verte sur le commit proposé ;
- la documentation et les exemples sont actualisés ;
- aucun secret ni jeu de données confidentiel n'est ajouté ;
- les limites connues et les étapes de recette sont explicites ;
- la PR est revue et fusionnée uniquement après autorisation.

## 8. Suivi d'avancement

| Élément | Statut au démarrage |
|---|---|
| Cahier des charges V3 | Référence fonctionnelle préparée |
| Plan d'intégration V3 | En cours de proposition dans cette branche |
| PR #4 sécurité | Ouverte, revue/validation requise |
| PR #5 frontend/auth | Ouverte, dépend de la PR #4 |
| Modèle portefeuille V3 | À analyser puis développer |
| Migrations et tests V3 | À réaliser par lot |
| IA V3 avec workflows et sources | Non déclarée opérationnelle |
| Documents et exports V3 | Non déclarés opérationnels |

**Important :** ce plan ne constitue ni une recette technique ni une certification de sécurité. Les fonctionnalités ne seront déclarées opérationnelles qu'après implémentation, tests, revue et validation.
