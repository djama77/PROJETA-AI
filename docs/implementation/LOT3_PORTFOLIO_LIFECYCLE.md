# Lot 3 — Portefeuille et cycle de vie des projets

## Objectif
Livrer le premier module métier de la V3 : une vue portefeuille par organisation, des références stables, des versions historisées et un cycle de vie contrôlé par des transitions autorisées.

## Fonctionnalités incluses
- Référence unique de projet dans l'organisation, au format PRJ généré.
- Version initiale créée à la création du projet.
- Nouvelle version à chaque modification métier prise en charge.
- Historique des transitions avec étape précédente, étape cible, justification, auteur authentifié et date.
- États : idée, diagnostic, conception, planification, mise en œuvre, suspendu, clôturé et annulé.
- Transitions explicites définies dans l'API ; les étapes clôturée et annulée sont terminales.
- Filtrage du portefeuille par organisation, étape, secteur et recherche, avec pagination.
- Suppression physique limitée aux projets encore à l'étape « idée ».
- Contrôle optimiste des mises à jour lorsqu'un expected_version est fourni.
- Interface portefeuille avec recherche, filtre d'étape et commande de transition réservée aux administrateurs et chefs de projet.

## Règles d'accès
- Tous les projets sont filtrés côté API par l'organisation authentifiée.
- Lecture : utilisateur authentifié de l'organisation.
- Création et modification : administrateur, chef de projet ou éditeur.
- Transition de cycle de vie : administrateur ou chef de projet.
- L'identité de l'auteur est déterminée par le jeton et le compte côté serveur, jamais par un champ client.
- La justification d'une transition est obligatoire (10 caractères minimum).

## Migration et conservation des données
La migration 20261225_0002_portfolio_lifecycle.py ajoute les références, les versions et l'historique. Elle attribue une référence aux projets existants et crée une version initiale à partir de leurs informations actuelles. Les enregistrements projets existants sont conservés.

## API
- GET /api/v1/projects/portfolio — portefeuille filtré et paginé.
- GET /api/v1/projects — liste des projets de l'organisation.
- POST /api/v1/projects — création et version initiale.
- GET /api/v1/projects/{id}/versions — historique des versions.
- GET /api/v1/projects/{id}/lifecycle — historique du cycle de vie.
- POST /api/v1/projects/{id}/transition — transition contrôlée.
- PATCH /api/v1/projects/{id} — mise à jour avec version attendue facultative.
- DELETE /api/v1/projects/{id} — suppression possible uniquement à l'étape idée.

## Transitions autorisées
| Étape actuelle | Étapes cibles |
|---|---|
| Idée | Diagnostic, Annulé |
| Diagnostic | Idée, Conception, Suspendu, Annulé |
| Conception | Diagnostic, Planification, Suspendu, Annulé |
| Planification | Conception, Mise en œuvre, Suspendu, Annulé |
| Mise en œuvre | Planification, Suspendu, Clôturé |
| Suspendu | Diagnostic, Conception, Planification, Mise en œuvre, Annulé |
| Clôturé | Aucune |
| Annulé | Aucune |

Ces transitions constituent une première règle par défaut. Les étapes et les droits d'approbation doivent être confirmés avec les responsables métier avant une utilisation institutionnelle.

## Tests attendus
- Migration sur base vide et base héritée.
- Conservation des projets historiques et génération de leur référence/version initiale.
- Références uniques dans une organisation.
- Isolation du portefeuille, des versions et de l'historique entre organisations.
- Contrôle des rôles pour les transitions.
- Transitions valides et refus des sauts d'étape.
- Justification obligatoire et historique attribué à l'utilisateur authentifié.
- Conflit de version en cas de modification obsolète.
- Refus de suppression physique après l'étape idée.
- Typecheck et build du frontend.

## Hors périmètre de ce lot
- Programme/portefeuille multi-projets avec hiérarchie budgétaire.
- Gantt, dépendances de tâches et gestion de ressources.
- Circuit d'approbation configurable par institution.
- Archivage réglementaire, signature électronique et journal d'audit inviolable.
- Import massif et synchronisation avec systèmes tiers.

## Statut
<badge>Livré dans main</badge> PR #9 fusionnée après succès des tests backend, du typecheck et du build frontend. Commit d'intégration : dc80e01ba0fae478bf04b6895a7487a177fc8ee2. Les étapes et transitions restent à faire valider par les responsables métier avant utilisation institutionnelle. Aucun déploiement n'a été effectué.
