# Matrice de conformité — PROJETA AI / Cahier des charges V3

> **Statut : matrice de contrôle provisoire, à compléter après extraction intégrale du document Word V3.**
>
> Le fichier de référence est `PROJETA_AI_Cahier_des_charges_V3_integral.docx` à la racine du dépôt. Cette matrice ne prétend pas remplacer une lecture ligne par ligne de ce document. Elle consolide les exigences identifiables dans le README, le cahier des charges Markdown, l'architecture, la feuille de route et les lots de développement actuellement ouverts.

## 1. Règle de conformité à appliquer à chaque lot

Un lot ne peut être déclaré « conforme et terminé » que si les éléments suivants sont tous démontrés :

1. **Exigence traçable** : chaque fonction correspond à une exigence V3 identifiée (ID, section, page/paragraphe du document source).
2. **Interface utilisable** : écran accessible depuis le parcours du projet, états vide/chargement/erreur, validations et messages compréhensibles.
3. **API et règles métier** : opérations réelles, validations côté serveur, erreurs explicites, pas de simple maquette ni de données fictives présentées comme réelles.
4. **Sécurité** : authentification, rôles autorisés, cloisonnement par organisation et par projet, contrôle des objets liés.
5. **Persistance** : modèles et migration Alembic réversible/contrôlée, contraintes d'unicité et types numériques/dates adaptés.
6. **Traçabilité** : journalisation des créations, modifications, validations et rejets, avec auteur et horodatage.
7. **Tests** : tests positifs, négatifs, droits, cloisonnement, contraintes et régression.
8. **Documentation** : routes, schémas, limites et procédure de recette documentés.
9. **CI** : backend, vérification TypeScript et build frontend réussis sur le commit exact soumis.
10. **Recette métier** : scénario complet validé par un responsable métier avant fusion.

Une CI verte ne suffit donc pas, à elle seule, à déclarer un lot conforme.

## 2. Matrice des lots

| Lot | Périmètre contrôlé | Éléments présents dans le dépôt | État de conformité |
|---|---|---|---|
| 0 | Cadrage V3, architecture, feuille de route et critères d'acceptation | Document Word V3, cahiers des charges Markdown, architecture et roadmap | **À vérifier intégralement** : extraction et correspondance V3 encore nécessaires |
| 1 | Authentification, utilisateurs, organisations, rôles et isolation | Socle intégré à main et utilisé par les modules suivants | **Socle présent** ; recette sécurité complète à conserver comme prérequis |
| 2 | Connexion de l'interface au backend et gestion des sessions | Frontend et API de base | **Socle présent** ; tests E2E des parcours et erreurs à renforcer |
| 3 | Portefeuille, espaces projets, versions et cycle de vie | Portefeuille et transitions de projet dans main | **Socle présent** ; vérifier toutes les transitions et autorisations selon V3 |
| 4 | Diagnostic, problèmes, besoins et parties prenantes | PR #11, modèles, API, interface, validation et 4 tests API | **Développé, recette métier restante** |
| 5 | Objectifs, résultats et cadre logique | PR #12, API, interface et 3 tests API | **Développé, recette méthodologique restante** |
| 6 | WBS, tâches, dépendances et calendrier Gantt | PR #14, API, interface et 6 tests API | **Développé, fonctions avancées à vérifier** : chemin critique, baseline, recalcul et écarts |
| 7 | Budget, financements et dépenses | PR #15 corrigée, migration 0006 et 6 tests API | **Périmètre nettoyé** ; recette financière, droits et rapprochements à compléter |
| 8 | Indicateurs, observations, vérification et progression | PR #17 reconstruite sur le lot 7 corrigé, migration 0007 et tests API | **Développé** ; recette de la CI finale et tests de sécurité/organisation à terminer |

## 3. Ordre de dépendance retenu

```text
main (lots 1–3)
  └── Lot 4 : Diagnostic
        └── Lot 5 : Objectifs et cadre logique
              └── Lot 6 : WBS / Gantt
                    └── Lot 7 : Budget / financement
                          └── Lot 8 : Suivi-évaluation
```

Les PR doivent rester empilées dans cet ordre. Les branches ne doivent pas être fusionnées individuellement dans un ordre différent de leurs dépendances.

## 4. Corrections effectuées sur la séparation des lots 7 et 8

- La branche `feat/lot7-budget-financing` a été nettoyée : suppression des fichiers de suivi-évaluation, de la migration 0007 et de leurs imports/routes.
- La PR #15 est désormais limitée au budget et à la migration `20261226_0006_budget_financing.py`.
- L'ancienne PR #16 a été fermée sans fusion car elle reposait sur l'ancienne branche mélangée.
- La PR #17 a été reconstruite à partir de la branche corrigée du lot 7 et contient uniquement le suivi-évaluation et la migration `20261226_0007_monitoring.py`.
- La comparaison entre la branche du lot 7 corrigé et la branche propre du lot 8 indique que le lot 8 ajoute 13 commits et ne présente pas de commits en retard par rapport à sa base.

## 5. Critères de recette supplémentaires à traiter

### Sécurité et cloisonnement
- Tester les accès inter-organisations pour chaque endpoint, y compris lecture, création, modification, validation et revue.
- Tester chaque rôle : administrateur, responsable de projet, éditeur, lecteur et réviseur selon les opérations.
- Vérifier qu'un identifiant d'objet provenant d'un autre projet ne peut jamais être utilisé.

### Méthodologie projet
- Vérifier les liens diagnostic → besoins → objectifs → résultats → activités → tâches → budget → indicateurs.
- Bloquer ou signaler les éléments orphelins et les incohérences.
- Prévoir une validation humaine à chaque étape structurante.

### Planification et finances
- Vérifier le calcul des durées, dépendances, cycles, jalons, chemin critique et écarts de calendrier.
- Vérifier les totaux, devises, sources de financement, dépenses et écarts budgétaires.
- Distinguer budget prévisionnel, financement confirmé, dépense engagée et dépense vérifiée.

### Suivi-évaluation
- Vérifier les valeurs initiales, cibles, sens de progression et unités.
- Ajouter la saisie désagrégée et les contrôles de cohérence des sous-totaux.
- Vérifier que seules les observations validées par un réviseur habilité alimentent les tableaux de bord.
- Ajouter les rapports périodiques, alertes et exports prévus par la V3.

## 6. Lots restant à développer ou à confirmer

À confronter au texte intégral V3 avant de fixer le découpage définitif :

- Gestion des risques et mesures d'atténuation.
- Gouvernance, responsabilités et matrice RACI.
- Gestion documentaire complète : dépôt, stockage, extraction, OCR, indexation et provenance.
- Assistant IA intégré, avec références aux documents et séparation faits / hypothèses / estimations / propositions IA.
- Contrôles de cohérence intermodules.
- Génération de livrables Word, Excel et PDF.
- Tableaux de bord, rapports, exports et historique d'audit global.
- Tests end-to-end et pilote utilisateur.

## 7. Conditions de clôture

Aucun lot ne passe à l'état « terminé » sur la seule base de son écran ou de sa CI. Le responsable de lot doit joindre :
- les IDs d'exigences V3 couvertes ;
- les fichiers et endpoints concernés ;
- les tests et leur résultat sur le SHA exact ;
- les limites connues et exigences reportées ;
- le procès-verbal ou la validation de recette métier.

**Règle de gouvernance :** ne pas fusionner dans `main` tant que les lots dépendants, la matrice V3 et la recette de bout en bout ne sont pas validés.
