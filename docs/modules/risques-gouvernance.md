# Module V3 — Risques et gouvernance

## Finalité

Le module permet à l'équipe projet de tenir un registre structuré des risques, d'organiser les responsabilités et de conserver une trace des décisions de gouvernance. Il complète le diagnostic, le cadre logique, la planification WBS/Gantt, le budget et le suivi-évaluation.

## 1. Registre des risques

Chaque risque comporte un code, une catégorie, un intitulé, une description, ses causes, ses conséquences, un responsable, des mesures de prévention ou d'atténuation, un plan de contingence et une date de revue.

La probabilité et l'impact sont évalués sur une échelle de 1 à 5. Le score est calculé par multiplication :

- 1 à 4 : faible ;
- 5 à 9 : modéré ;
- 10 à 16 : élevé ;
- 17 à 25 : critique.

Le score initial est conservé. Le score résiduel est initialisé au même niveau et ne change qu'à l'occasion d'une revue explicite. Chaque revue enregistre les valeurs résiduelles, le statut, un commentaire, l'auteur et la date. Les niveaux de risque sont des repères d'aide à la décision et ne remplacent pas le jugement du comité compétent.

## 2. Matrice RACI

Les affectations RACI sont rattachées à une tâche WBS ou à une activité du projet :

- R — Réalise : exécute le travail ;
- A — Redevable : répond du résultat et arbitre ;
- C — Consulté : apporte un avis ;
- I — Informé : reçoit l'information.

Le système interdit plusieurs « A » pour une même tâche ou activité. Les affectations restent rattachées au projet et sont protégées par le cloisonnement organisationnel.

## 3. Registre des décisions

Les décisions indiquent la date, l'objet, le contenu, l'autorité ou l'instance compétente et, le cas échéant, la référence du procès-verbal. Une décision nouvellement saisie reste en brouillon. Sa validation ou son rejet nécessite un rôle habilité et un commentaire explicite.

## 4. Sécurité et traçabilité

- Authentification obligatoire et contrôle des rôles.
- Isolation par organisation et vérification de l'appartenance de la tâche ou de l'activité au projet.
- Journalisation des créations, revues et validations dans le journal d'audit.
- Validation humaine : aucune décision institutionnelle n'est prise automatiquement par l'application.
- Migration Alembic réversible : `20261226_0008`.

## 5. Limites de cette première version

La matrice RACI est gérée par affectations et non encore par export matriciel avancé. Les seuils de cotation sont des paramètres méthodologiques initiaux à confirmer par l'organisation. Les notifications, alertes automatiques d'échéance, cartographie thermique interactive et génération IA de plans de réponse restent des évolutions ultérieures.
