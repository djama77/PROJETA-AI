# Audit technique PROJETA-AI — 17 décembre 2026

## Périmètre et méthode

Audit statique du dépôt `djama77/PROJETA-AI` sur la branche `main`, commit de référence `2ad0447637ded85f3b147b230a15d3150e2ccf94`, complété par l'analyse de l'archive `PROJETA-AI-v2.zip` fournie avec la demande.

Cet audit porte sur l'architecture, les routes API, les modèles, les schémas, l'interface, les tests, la CI et les risques de sécurité. Il ne constitue pas un audit d'intrusion ni une certification de sécurité. Aucun test de pénétration n'a été exécuté.

## Synthèse

Le dépôt contient une interface Next.js/React/TypeScript, une API FastAPI/SQLAlchemy et un début de domaine métier pour la gestion de projets publics. Le prototype ZIP contient des fonctions complémentaires (diagnostic, cadre logique, budget, indicateurs, risques, validations humaines, exports DOCX/XLSX), mais il ne doit pas remplacer l'architecture existante.

**État : socle de développement uniquement — non prêt pour des données réelles ou un déploiement institutionnel.**

## Constats classés par priorité

### P0 — Bloquant : absence d'authentification et d'autorisation API

Les routes projets et domaine ne dépendent d'aucune identité utilisateur. Les opérations de lecture, création, modification et suppression des projets sont accessibles sans contrôle de rôle. Le contrôle d'accès doit être implémenté côté serveur, pas seulement dans l'interface.

**Risque :** exposition, modification ou suppression de données de projets par un appel direct à l'API.

**Correction requise :** authentification robuste, mots de passe hachés avec une bibliothèque éprouvée, sessions/tokens sécurisés, rôles et permissions, contrôle d'accès sur chaque ressource, révocation/expiration et tests négatifs.

### P0 — Bloquant : absence d'isolation organisationnelle

Le modèle `Project` ne porte pas de propriétaire organisationnel et les requêtes ne filtrent pas par périmètre d'accès.

**Risque :** impossibilité de garantir la séparation entre ministères, institutions, unités ou partenaires.

**Correction requise :** modèle Organization/OrganizationalUnit, adhésions et rôles, rattachement obligatoire des projets à une organisation, filtrage systématique dans chaque route et tests inter-organisations.

### P0 — Bloquant : revue humaine non authentifiée

La revue des propositions IA accepte un champ `reviewer` fourni par le client. Il ne prouve pas l'identité ni l'habilitation du valideur. Les routes d'audit sont également accessibles sans autorisation.

**Risque :** fausse attribution d'une validation, décision non autorisée et journal d'audit consultable sans droit.

**Correction requise :** déduire le valideur de la session authentifiée, appliquer une permission dédiée, journaliser l'identité serveur, l'horodatage et la version de l'objet. Une proposition acceptée ne doit jamais être appliquée automatiquement sans prévisualisation et confirmation explicite d'un utilisateur habilité.

### P1 — Important : contrôles de cohérence des relations incomplets

Dans les routes métier, l'existence d'un objectif ou d'une activité liée est vérifiée, mais pas systématiquement son appartenance au même projet que la ressource créée. Cela peut produire des liens inter-projets incohérents.

**Correction requise :** valider chaque relation avec une requête qui inclut le `project_id` attendu et ajouter des tests d'association croisée.

### P1 — Important : données financières en nombres flottants

Les coûts unitaires et quantités utilisent des `Float`. Les nombres flottants binaires peuvent produire des écarts d'arrondi pour des montants monétaires.

**Correction requise :** utiliser un type décimal adapté, définir les règles d'arrondi et tester les agrégations par devise. Ne jamais agréger des devises différentes.

### P1 — Important : modèle d'avancement simplifié

Le tableau de bord calcule une moyenne arithmétique des avancements d'activités, sans pondération ni règle métier configurable. En l'absence d'activité, il renvoie 0, ce qui peut être confondu avec un avancement effectivement mesuré.

**Correction requise :** documenter la méthode, distinguer « non renseigné » de zéro et prévoir une pondération seulement si elle est validée par le métier.

### P1 — Important : interface encore en mode démonstration

La page principale conserve des projets d'exemple dans l'état local du navigateur ; la création d'un projet n'est pas persistée par l'API. La bibliothèque documentaire conserve uniquement des métadonnées en mémoire et ne téléverse pas les fichiers.

**Risque :** l'utilisateur peut confondre une démonstration visuelle avec une sauvegarde réelle.

**Correction requise :** connecter les écrans à l'API sécurisée, supprimer les données fictives de l'espace réel et afficher clairement l'état de démonstration tant que la persistance n'existe pas. Le téléversement documentaire devra passer par un stockage privé et des contrôles de fichiers.

### P1 — Important : tests insuffisants

Le test métier visible couvre essentiellement l'agrégation budgétaire. Il ne couvre pas les permissions, l'isolation, les validations, les associations entre projets, les transitions IA, les exports ou les parcours frontend.

**Correction requise :** tests unitaires et d'intégration API, tests de sécurité par rôle et organisation, tests de non-régression des calculs et tests end-to-end.

### P2 — À planifier : migrations et exploitation

Le démarrage utilise `Base.metadata.create_all` et le README indique que les migrations Alembic restent à faire. La stratégie de migration, sauvegarde/restauration, journalisation opérationnelle et supervision doivent être formalisées avant pilote.

## Comparaison avec l'archive PROJETA-AI-v2.zip

L'archive fournit un prototype FastAPI autonome avec :
- diagnostic, cadre logique, activités, budgets, indicateurs et risques ;
- tableau de bord avec agrégation par devise ;
- demandes de validation et décisions humaines ;
- proposition IA via fournisseur externe configurable ;
- exports Word et Excel.

Éléments réutilisables comme références fonctionnelles : champs métier, parcours de saisie, distinction des devises, états de validation et besoins d'export.

Éléments à ne pas recopier tels quels :
- authentification artisanale et secret généré aléatoirement au démarrage ;
- absence de migrations ;
- absence de tests complets ;
- intégration IA directe et dépendante d'un seul fournisseur ;
- interface monolithique prototype.

La cible recommandée reste l'architecture Next.js/TypeScript + FastAPI/SQLAlchemy déjà présente dans le dépôt, avec services métier et fournisseurs IA abstraits.

## CI et fusion

- Une exécution CI initiale sur la branche de travail a échoué pendant la collecte pytest (import du module `app`) et pendant la configuration Node (cache npm sans fichier lock).
- Des exécutions ultérieures ont réussi, y compris celle de `main` après fusion du lot précédent. Le succès CI actuel ne couvre toutefois pas les lacunes fonctionnelles et de sécurité relevées ci-dessus.
- La PR précédente a été fusionnée alors que sa description demandait d'attendre les contrôles CI et la validation explicite. À l'avenir, les critères de fusion doivent être contrôlés avant toute fusion.
- La lecture de la protection de branche a retourné un refus d'accès de l'intégration GitHub. L'état réel de la protection `main` n'a donc pas pu être confirmé ; ne pas supposer qu'elle est activée.

## Plan d'amélioration recommandé

1. **Lot 0 — Gouvernance et garde-fous :** exiger PR, CI verte, revue et validation explicite ; vérifier les règles de protection de `main` dans les paramètres GitHub.
2. **Lot 1 — Sécurité :** authentification, rôles, organisations, isolation, autorisations des routes et audit attribué à l'identité serveur.
3. **Lot 2 — Intégrité métier :** cohérence des relations, décimaux financiers, validation des dates, règles de calcul documentées et tests.
4. **Lot 3 — Frontend connecté :** authentification UI, portefeuille persistant, formulaires métier, états d'erreur/chargement et suppression des données fictives en mode réel.
5. **Lot 4 — Modules issus du ZIP :** diagnostic, cadre logique, exports DOCX/XLSX, workflows de validation et assistant IA transversal avec validation humaine.
6. **Lot 5 — Documents et exploitation :** stockage privé, limites de fichiers, migrations Alembic, sauvegardes/restauration, supervision et préparation du pilote.

## Règles de réalisation

- Aucune modification directe de `main`.
- Chaque lot sur une branche dédiée et une PR distincte.
- Aucun merge automatique.
- Aucun déploiement ni usage de données réelles avant la clôture des P0 et validation explicite du propriétaire.
- Toute proposition IA reste une proposition ; aucune donnée officielle n'est modifiée sans prévisualisation et validation humaine.
