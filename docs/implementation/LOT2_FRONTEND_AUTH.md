# Lot 2 — Connexion du frontend à l'authentification

## Portée livrée
- Page de connexion en français à l'adresse `/login`.
- Appels serveur Next.js vers l'API FastAPI : `/api/auth/login`, `/api/auth/me` et `/api/auth/logout`. La route de déconnexion appelle maintenant `POST /api/v1/auth/logout` pour invalider le jeton côté serveur avant d'effacer les cookies locaux.
- Jeton d'accès conservé dans un cookie `HttpOnly`, `SameSite=Lax`, `Secure` en production ; aucun jeton n'est exposé au JavaScript du navigateur.
- Protection des pages `/` et `/documents` par middleware ; les routes API vérifient ensuite le jeton auprès du backend.
- Affichage du compte connecté et bouton de déconnexion.
- Liste des projets chargée depuis l'API de l'organisation ; création d'un projet persistée via le backend.
- Bouton de création affiché aux rôles administrateur, chef de projet et éditeur. Le backend reste l'autorité qui vérifie les permissions.
- Suppression des projets fictifs initiaux du tableau de bord.

## Configuration
Dans l'environnement du frontend, définir `PROJETA_API_URL` vers l'URL privée du serveur FastAPI, sans suffixe `/api/v1`. Exemple local : `http://127.0.0.1:8000`.
Le backend doit être configuré avec `PROJETA_SECRET_KEY`, sa base de données migrée avec `alembic upgrade head`, puis un compte administrateur doit être provisionné selon `backend/SECURITY.md`.
Le fichier `.env.example` documente les variables ; il ne contient aucune vraie clé.

## Parcours de test manuel
1. Ouvrir `/login` sans cookie : le formulaire s'affiche.
2. Essayer un mot de passe incorrect : un message d'erreur doit s'afficher.
3. Se connecter avec un compte actif : redirection vers le tableau de bord.
4. Vérifier le nom et l'adresse du compte.
5. Créer un projet avec un rôle autorisé : il doit être sauvegardé par l'API et apparaître après rechargement.
6. Se déconnecter : Next.js demande la révocation du jeton à l'API, puis efface les cookies et redirige vers `/login`. Vérifier que l'ancien jeton retourne ensuite HTTP 401 sur `/api/v1/auth/me`.
7. Essayer d'ouvrir `/documents` sans session : redirection vers `/login`.

## Limites explicites
- Aucun formulaire public d'inscription : les comptes sont créés par un administrateur ; l'inscription publique d'organisation reste désactivée.
- La bibliothèque documentaire demeure une interface locale de métadonnées. Le téléversement sécurisé et le stockage serveur ne sont pas inclus dans ce lot.
- Les modules de conception autres que la liste et la création des projets ne sont pas encore connectés.
- Les jetons expirés sont rejetés par le backend ; l'écran redirige l'utilisateur vers la connexion au premier appel qui constate l'expiration. Si l'API est indisponible pendant la déconnexion, les cookies locaux sont supprimés mais la révocation distante n'est pas confirmée.
- Le cookie `SameSite=Lax` limite les envois intersites classiques ; une politique CSRF dédiée (validation stricte de l'origine et/ou jeton CSRF) reste à définir avant une exposition publique. La limitation de débit est assurée côté API pour une instance locale ; une protection partagée reste nécessaire en multi-instance.
- Le comportement de bout en bout doit être testé dans l'environnement de déploiement avec une API et une base réellement configurées.

Ce lot ne constitue pas une homologation de sécurité ni une autorisation d'utiliser des données sensibles en production.
