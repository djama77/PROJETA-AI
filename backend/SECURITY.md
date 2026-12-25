# Sécurité et déploiement — Lot 1

## Fonctions livrées
- Authentification par jeton Bearer signé HMAC-SHA256 avec durée de vie configurable.
- Révocation des jetons actifs d’un compte via un numéro de version de session et la route `POST /api/v1/auth/logout`.
- Temporisation des connexions : 5 échecs par adresse IP sur une fenêtre de 15 minutes dans le processus local.
- Hachage de mot de passe PBKDF2-HMAC-SHA256 avec sel aléatoire et 310 000 itérations.
- Comptes, organisations et adhésions avec rôles : `admin`, `project_manager`, `editor`, `reviewer`, `viewer`.
- Filtrage des projets par organisation sur les routes projets, domaine et tableau de bord.
- Contrôle des rôles pour les écritures, la suppression, la consultation du journal et la validation humaine.
- Identité d'auteur et de valideur issue du compte authentifié ; les champs d'identité client ne sont pas utilisés.
- Migration Alembic pour les bases historiques : les projets existants sont rattachés à une organisation historique.

## Variables obligatoires
Définir `PROJETA_SECRET_KEY` avec une valeur aléatoire secrète d'au moins 32 caractères. Ne jamais la versionner.
Définir `DATABASE_URL` vers la base utilisée par l'environnement.
`PROJETA_TOKEN_TTL_SECONDS` règle la durée de vie du jeton (défaut : 3600 secondes).
`PROJETA_ALLOW_ORG_REGISTRATION` doit rester à `false` en production. La création initiale d'une organisation est désactivée par défaut ; l'activer temporairement uniquement pendant le provisionnement initial, puis la désactiver.

## Migration et démarrage
Depuis le dossier `backend`, installer les dépendances puis exécuter `alembic upgrade head` avant de démarrer l'API.
La migration conserve les projets existants en les affectant à « Organisation historique PROJETA AI ». L'accès à ces projets doit ensuite être attribué à des comptes autorisés par un administrateur ; aucun compte historique n'est créé automatiquement.
Pour une nouvelle base, la migration crée le schéma par opérations Alembic explicites et versionnées. Pour attribuer un premier compte administrateur à l'organisation historique (et donc aux projets existants), définir temporairement PROJETA_BOOTSTRAP_ADMIN_EMAIL, PROJETA_BOOTSTRAP_ADMIN_NAME et PROJETA_BOOTSTRAP_ADMIN_PASSWORD, puis lancer `python scripts/provision_admin.py` depuis `backend/`. Le script peut cibler une autre organisation avec PROJETA_BOOTSTRAP_ORGANIZATION_ID. Le mot de passe n'est jamais affiché.

## Limites à traiter avant production
- Remplacer le limiteur en mémoire par un mécanisme partagé (proxy/API gateway ou stockage partagé) pour tout déploiement multi-processus ou multi-instance.
- Mettre en place une procédure sécurisée de réinitialisation des mots de passe.
- Ajouter des tests d'intégration multi-organisations sur chaque route et une revue de sécurité indépendante.
- Configurer HTTPS, gestionnaire de secrets, sauvegardes chiffrées, surveillance et rotation des secrets.
- Le schéma d'adhésion livré est volontairement mono-organisation par compte dans cette première version.
- Le champ `created_by_user_id` reste nullable pour préserver l'historique des projets antérieurs à l'authentification.

Ce lot ne constitue pas une certification de sécurité ni une autorisation de traiter des données réelles sensibles.
