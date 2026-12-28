# Module V3 — Bibliothèque documentaire

## Finalité

Centraliser les pièces de référence des projets, conserver leur provenance et rendre leur contenu consultable sans confondre texte extrait et validation humaine.

## Formats et limites

Formats pris en charge dans cette première version : PDF, DOCX, XLSX, PPTX, TXT et CSV. La taille maximale est de 15 Mo par fichier. Les extractions sont bornées à 500 000 caractères et, pour les PDF, à 250 pages. Les feuilles Excel sont limitées à 5 000 lignes chacune.

## Données conservées

Pour chaque fichier, PROJETA AI conserve l'organisation, le projet éventuellement associé, le nom d'origine, le type, la taille, l'empreinte SHA-256, la catégorie, la description, la date d'import, l'utilisateur déposant et le statut d'extraction. Le binaire est stocké sur le serveur de l'API ; les métadonnées et le texte extrait sont enregistrés en base.

## Extraction et traçabilité

- PDF : extraction page par page, avec repères [Page PDF N].
- DOCX : paragraphes et tableaux.
- XLSX : noms des feuilles et contenu tabulaire.
- PPTX : texte des diapositives et tableaux.
- TXT/CSV : décodage UTF-8, avec repli Windows-1252.

Un PDF sans texte exploitable reçoit le statut needs_ocr. L'application signale le besoin d'OCR, mais ne prétend pas effectuer de reconnaissance OCR dans ce lot. Les formats corrompus ou non extractibles restent signalés comme échec d'extraction ; le fichier original peut être téléchargé.

## Sécurité

- Authentification obligatoire et autorisations par rôle.
- Isolation par organisation pour la liste, la lecture, le téléchargement et la suppression.
- Vérification de l'appartenance du projet à l'organisation avant rattachement.
- Noms de stockage générés côté serveur ; le nom d'origine ne sert jamais de chemin disque.
- Contrôle d'extension, de taille et de signature élémentaire du fichier.
- Détection des doublons par SHA-256 dans le même espace projet.
- Journalisation des imports et suppressions pour les documents liés à un projet.

## Déploiement

La variable PROJETA_DOCUMENT_STORAGE_DIR désigne le répertoire de stockage. En production, ce répertoire doit être un volume persistant, sauvegardé et accessible par toutes les instances de l'API. Le stockage local éphémère d'une fonction serverless ne convient pas. Une future intégration S3 ou stockage objet compatible pourra remplacer cette couche.

## Migration et limites

Migration Alembic réversible : 20261226_0009.

La recherche plein texte, l'indexation par passages, l'OCR, l'analyse IA sourcée, la gestion avancée des versions documentaires et le stockage objet restent à développer. Le texte extrait constitue une aide à la consultation ; il ne remplace jamais le document original.
