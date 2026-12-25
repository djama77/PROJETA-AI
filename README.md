# PROJETA AI

**Plateforme intelligente de conception, de planification et de gestion de projets**

PROJETA AI est un projet indépendant visant à accompagner les utilisateurs dans la conception méthodique de projets, depuis l'identification d'un problème jusqu'à la préparation des outils de planification, de budgétisation et de suivi-évaluation.

> **Statut :** prototype en développement. Le socle d'authentification, les rôles, l'isolation des organisations et l'espace projets sont intégrés dans `main`. Le portefeuille et le cycle de vie V3 (références, versions, transitions et historique) sont intégrés dans `main`. Les fonctions métier non encore livrées restent indiquées comme telles.

## Objectif

Transformer les fondements de la gestion de projet en un parcours guidé, cohérent, traçable et vérifiable. La plateforme devra relier le diagnostic, les besoins, les parties prenantes, les objectifs, les résultats, les activités, les ressources, le calendrier, le budget, les risques et les indicateurs.

## Principes fondamentaux

- **Méthodologie :** appliquer les outils reconnus de gestion de projet (SMART, SWOT, cadre logique, WBS/SDP, Gantt, RACI, gestion des risques et suivi-évaluation).
- **Traçabilité :** relier les informations aux documents sources et distinguer faits, hypothèses, estimations et propositions de l'IA.
- **Contrôle humain :** aucune proposition générée ne devient une donnée validée sans vérification.
- **Cohérence :** vérifier les liens entre objectifs, résultats, activités, ressources, délais, budget et indicateurs.
- **Progressivité :** développer et tester les modules par étapes.
- **Confidentialité :** ne jamais publier de données personnelles, de documents sensibles ou de secrets d'accès.

## Périmètre fonctionnel envisagé

1. Création et gestion des projets.
2. Importation, classement et analyse de documents.
3. Diagnostic territorial, sectoriel et institutionnel.
4. Analyse des problèmes, besoins et parties prenantes.
5. Formulation des objectifs et résultats.
6. Cadre logique et théorie du changement.
7. Décomposition WBS/SDP et planification Gantt.
8. Estimation des ressources et budgétisation.
9. Analyse et suivi des risques.
10. Gouvernance, responsabilités et matrice RACI.
11. Suivi-évaluation et tableaux de bord.
12. Génération de livrables professionnels.

## Fonctionnalités déjà intégrées dans le dépôt

- Connexion et déconnexion avec révocation de session côté API.
- Gestion des comptes, organisations et rôles, avec filtrage des données par organisation.
- Espace de travail protégé et liste/création de projets connectées à l'API.
- Portefeuille filtrable, références uniques, versions historisées et transitions de cycle de vie contrôlées.
- Les modules de diagnostic, cadre logique, planification, budget, suivi-évaluation et génération documentaire restent à développer.

Les fonctionnalités intégrées sont un prototype technique et ne constituent pas une homologation de sécurité ou une validation de production.

## Structure du dépôt

- `docs/cahier-des-charges/` : spécifications fonctionnelles et techniques.
- `docs/architecture/` : architecture cible et décisions techniques.
- `docs/roadmap/` : étapes de développement.
- `examples/` : cas de démonstration non sensibles.
- `templates/` : modèles de documents.
- `tests/` : tests automatisés, à créer avec le code.

## Démarrage

Consulter d'abord :
- [Cahier des charges](docs/cahier-des-charges/CAHIER_DES_CHARGES.md)
- [Architecture cible](docs/architecture/ARCHITECTURE.md)
- [Feuille de route](docs/roadmap/ROADMAP.md)
- [Guide de contribution](CONTRIBUTING.md)

## Cas de démonstration

Un cas d'étude pourra porter sur la conception d'un projet d'accompagnement à l'insertion économique des jeunes dans la région d'Ali-Sabieh, en cohérence avec le PND ADEEG 2025–2030. Les données devront être documentées et les hypothèses clairement signalées.

## Références d'inspiration

- [IOM – Project Proposal Generator](https://github.com/iom/proposal_drafter)
- [PlanExe2](https://github.com/PlanExeOrg/PlanExe2)
- [OpenProject](https://github.com/opf/openproject)

Ces dépôts servent de références d'étude. PROJETA AI doit développer sa propre identité, sa documentation et son implémentation, dans le respect des licences applicables.

## Licence

Aucune licence open source n'est encore choisie. Le statut juridique du code devra être décidé avant une diffusion publique formelle.
