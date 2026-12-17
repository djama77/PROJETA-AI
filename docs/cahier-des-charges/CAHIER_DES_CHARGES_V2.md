# Cahier des charges fonctionnel et technique — PROJETA-AI V2

**Version :** 2.0  
**Statut :** proposition de référence à valider avant développement des lots applicatifs  
**Périmètre :** gestion des projets publics uniquement  
**Orientation IA :** assistance intégrée à tous les modules, avec validation humaine obligatoire  
**Dépôt :** https://github.com/djama77/PROJETA-AI

---

## 1. Objet et vision

PROJETA-AI V2 est une plateforme web intégrée destinée à la conception, la planification, la budgétisation, l'exécution, le suivi-évaluation et le pilotage des projets publics. Elle s'adresse aux administrations, ministères, établissements et organismes publics, unités de gestion de projets, équipes techniques et responsables territoriaux.

La plateforme doit couvrir le cycle de vie d'un projet public, depuis son identification jusqu'à sa clôture et à la capitalisation des résultats. Elle doit relier les données de programmation, les activités, les ressources, les dépenses, les indicateurs, les risques et les décisions dans un référentiel commun.

L'IA est une assistance transversale : elle peut analyser, expliquer, détecter, proposer et préparer des contenus. Elle ne prend aucune décision administrative, budgétaire ou institutionnelle et ne valide jamais seule une donnée, un rapport, une dépense, un changement de cible ou un statut de projet.

## 2. Objectifs

### 2.1 Objectif général

Mettre à disposition des acteurs publics un système fiable et traçable pour gérer un portefeuille de projets publics et améliorer la qualité de leur conception, leur exécution et leur suivi.

### 2.2 Objectifs spécifiques

- Centraliser les projets publics dans un portefeuille structuré.
- Harmoniser les fiches projets et les référentiels méthodologiques.
- Relier diagnostic, objectifs, résultats, activités, coûts et indicateurs.
- Planifier les activités, jalons, dépendances et responsabilités.
- Construire et suivre les budgets prévisionnels et les dépenses réelles.
- Mesurer l'avancement physique et financier.
- Organiser le suivi-évaluation à partir d'indicateurs vérifiables.
- Anticiper les risques et suivre les mesures correctives.
- Produire des rapports et tableaux de bord adaptés aux décideurs.
- Fournir une assistance IA explicable, sourcée et soumise à validation.
- Conserver l'historique des versions, modifications, validations et décisions.

## 3. Périmètre fonctionnel

### 3.1 Inclus

1. Gestion du portefeuille des projets publics.
2. Identification, fiche et cycle de vie des projets.
3. Diagnostic et analyse documentaire.
4. Cadre logique, objectifs et chaîne de résultats.
5. Planification opérationnelle, WBS et Gantt.
6. Budget prévisionnel, financement et dépenses réelles.
7. Indicateurs, suivi-évaluation et résultats.
8. Gestion des risques, problèmes et mesures correctives.
9. Gouvernance, acteurs, responsabilités et circuits de validation.
10. Rapports automatiques et exports.
11. Tableaux de bord opérationnels, institutionnels et décisionnels.
12. Assistant IA intégré à chaque module.
13. Gestion documentaire, traçabilité, sécurité et audit.

### 3.2 Hors périmètre initial

- Exécution bancaire ou paiement en ligne.
- Comptabilité générale et remplacement des logiciels financiers officiels.
- Passation électronique des marchés publics et signature électronique qualifiée.
- Gestion de la paie et des ressources humaines institutionnelles.
- Publication automatique de données confidentielles.
- Décision autonome de l'IA.
- Remplacement des systèmes nationaux officiels de planification, budget ou statistiques.

Toute intégration avec un système public existant fera l'objet d'une spécification, d'une autorisation et d'un lot distinct.

## 4. Utilisateurs, rôles et habilitations

Les rôles sont attribués par organisation et, lorsque nécessaire, par projet. Un utilisateur peut avoir plusieurs rôles dans des périmètres différents.

- **Administrateur technique :** configuration technique, comptes, sécurité et paramètres globaux. N'approuve pas automatiquement les contenus métier.
- **Administrateur institutionnel :** gère l'organisation, les unités, les utilisateurs et les référentiels autorisés.
- **Responsable de portefeuille :** consulte et pilote le portefeuille dans son périmètre, compare les projets et prépare les arbitrages.
- **Directeur / décideur :** consulte les synthèses, formule des observations et valide les étapes relevant de sa délégation.
- **Chef de projet :** crée et met à jour le dossier projet, planifie, suit les activités, les coûts, les risques et les résultats.
- **Responsable financier :** renseigne ou vérifie les budgets, engagements et dépenses selon les habilitations.
- **Responsable suivi-évaluation :** définit les indicateurs, contrôle les valeurs, sources, cibles et rapports.
- **Contributeur / agent :** renseigne les activités ou données qui lui sont affectées.
- **Auditeur / lecteur :** consulte les éléments autorisés et l'historique sans modifier les données.

Le contrôle d'accès doit être fondé sur le rôle et le périmètre (organisation, programme, projet). Le principe du moindre privilège s'applique. Les opérations sensibles doivent être journalisées.

## 5. Cycle de vie du projet public

États proposés : **Idée → Identification → Diagnostic → Préparation → Évaluation / instruction → Approbation → Planification détaillée → En cours d'exécution → Suspendu (si justifié) → Achevé → Clôturé**.

Chaque transition doit être contrôlée par des règles métier et, selon le statut, une validation par une personne habilitée. Le système conserve la date, l'auteur, le motif, les pièces justificatives et la décision. Les statuts ne doivent pas être modifiés automatiquement par l'IA.

Les projets annulés ou abandonnés sont archivés avec motif et historique ; ils ne sont pas supprimés physiquement par un utilisateur métier.

## 6. Exigences fonctionnelles détaillées

### 6.1 Portefeuille des projets publics

- Créer un identifiant unique et stable pour chaque projet.
- Enregistrer titre, résumé, justification, secteur, programme, institution porteuse, unité responsable, partenaires, zone géographique, bénéficiaires, dates, durée et statut.
- Classer par ministère / institution, secteur, programme, région, préfecture, localité, source de financement et période.
- Gérer les liens entre programme, portefeuille et projet.
- Enregistrer coût total, financement acquis, financement attendu et gap de financement.
- Afficher les projets par statut, priorité, performance, risque et état de financement.
- Filtrer, rechercher, trier et exporter les listes selon les droits.
- Détecter les doublons potentiels sans fusion automatique.
- Permettre une comparaison de projets sur des critères homogènes.
- Conserver les versions successives des fiches projets.

**Critères d'acceptation :** un utilisateur autorisé peut créer, retrouver, filtrer et consulter les projets de son périmètre ; les données d'une autre institution ne sont pas accessibles sans autorisation ; les indicateurs de portefeuille sont recalculés à partir des données enregistrées et datées.

### 6.2 Identification, diagnostic et analyse documentaire

- Saisir le problème public, le contexte, la justification et les besoins.
- Décrire situation de référence, groupes concernés, causes, conséquences et contraintes.
- Construire un arbre à problèmes et un arbre à objectifs si pertinent.
- Enregistrer les parties prenantes, intérêts, influence, attentes et contributions.
- Importer des fichiers PDF, DOCX, XLSX, PPTX, CSV et TXT selon les limites de sécurité et de taille configurées.
- Conserver le fichier original, son nom, son type, sa taille, son auteur de dépôt, sa date et son empreinte numérique.
- Extraire le texte et les tableaux lorsque techniquement possible.
- Conserver la provenance des extraits : document, page, feuille, cellule ou section selon le format.
- Permettre la recherche documentaire et l'association d'une source à un projet ou à une affirmation.

**Règle de fiabilité :** une information extraite ou proposée par l'IA reste « à vérifier » jusqu'à confirmation humaine. Une source absente ou illisible doit être signalée.

### 6.3 Objectifs, résultats et cadre logique

Le système doit structurer les niveaux de résultats :
- Impact / objectif global.
- Effet / objectif spécifique.
- Produits / résultats attendus.
- Activités.
- Intrants / ressources.

Pour chaque niveau, enregistrer formulation, justification, responsable, échéance et liens avec les autres niveaux. Le cadre logique doit comporter, lorsque pertinent :
- indicateurs objectivement vérifiables ;
- situation de référence ;
- cibles et échéances ;
- sources et moyens de vérification ;
- hypothèses et facteurs externes ;
- risques associés.

Contrôles attendus : chaque activité doit contribuer à un produit ; chaque produit doit contribuer à un effet ; les indicateurs doivent mesurer le niveau auquel ils sont associés. Le système signale les liens manquants sans les compléter automatiquement comme des faits.

### 6.4 Planification opérationnelle, WBS et Gantt

- Décomposer le projet en composantes, lots, activités et tâches.
- Attribuer des codes WBS uniques.
- Définir livrables, critères d'achèvement, responsables, dates, durées et dépendances.
- Gérer les jalons et étapes de validation.
- Afficher vues liste, calendrier et Gantt.
- Identifier le chemin critique si le modèle de dépendances le permet.
- Enregistrer calendrier initial approuvé et calendrier actualisé.
- Mesurer retards et écarts de dates.
- Prévoir un historique des changements de calendrier et de leurs motifs.

### 6.5 Budget prévisionnel, financement et dépenses

Le budget doit être construit à partir des activités et ressources, sans confondre prévision, engagement et dépense payée.

Champs minimum d'une ligne budgétaire :
- code et libellé ;
- projet, composante et activité ;
- catégorie de coût ;
- quantité, unité, coût unitaire et montant calculé ;
- période budgétaire ;
- source de financement ;
- devise ;
- hypothèse de calcul et justificatif ;
- statut de validation.

Suivi financier :
- budget initial approuvé ;
- budget révisé approuvé ;
- financement acquis et attendu ;
- engagements, dépenses liquidées / payées selon le vocabulaire institutionnel retenu ;
- solde disponible ;
- taux d'exécution financière ;
- écarts entre prévision et réalisation.

Les formules, arrondis, règles de devise et périodes doivent être explicites et testés. Les dépenses réelles doivent être saisies ou importées par un utilisateur habilité et accompagnées d'une référence justificative. L'IA peut détecter des anomalies et préparer une analyse, mais ne valide ni dépense ni paiement.

### 6.6 Indicateurs et suivi-évaluation

Pour chaque indicateur :
- code et intitulé ;
- définition et niveau de résultat ;
- unité de mesure ;
- méthode de calcul ;
- désagrégations nécessaires ;
- valeur de référence et date ;
- cible et échéance ;
- valeurs périodiques observées ;
- source de vérification ;
- fréquence de collecte ;
- responsable ;
- date de mise à jour ;
- statut de vérification et commentaires.

Catégories : intrants, activités, produits, effets et impacts selon la logique du projet. Les valeurs sont historisées ; une correction ne doit pas écraser la valeur antérieure.

Le système calcule les taux uniquement lorsque la formule et les dénominateurs sont définis. Il doit signaler les valeurs manquantes, incohérentes, anciennes ou non vérifiées. Les données agrégées doivent conserver leur méthode d'agrégation et leurs sources.

### 6.7 Suivi physique et performance

- Suivre activités planifiées, réalisées, en retard et achevées.
- Enregistrer livrables et preuves de réalisation.
- Comparer avancement physique et exécution financière.
- Afficher les écarts et expliquer les méthodes de calcul.
- Détecter des situations nécessitant une revue : dépenses élevées sans réalisation correspondante, progression physique sans justificatifs, jalons dépassés, indicateurs sans mise à jour.
- Permettre au chef de projet de commenter et proposer une mesure corrective.

Aucun score global ne doit masquer les données élémentaires. Les règles de calcul et seuils doivent être paramétrables et documentés.

### 6.8 Risques, problèmes et mesures correctives

Pour chaque risque : identifiant, description, catégorie, cause, conséquence, probabilité, impact, criticité, propriétaire, mesure préventive, plan de réponse, échéance et statut. La matrice de criticité et ses seuils sont configurables.

Distinguer risque potentiel, problème déjà survenu, incident et décision corrective. Historiser les évaluations et les changements. L'IA peut suggérer des risques à partir des documents mais chaque risque proposé doit être confirmé par un responsable.

### 6.9 Gouvernance, RACI et décisions

- Définir comité de pilotage, unité de gestion, responsables et partenaires.
- Associer les acteurs aux projets et activités.
- Produire une matrice RACI (Réalise, Approuve, Consulté, Informé).
- Gérer registre des décisions, observations, actions et échéances.
- Configurer des circuits de revue et validation.
- Conserver auteur, date, décision, commentaire et pièce justificative.

Le circuit de validation doit être paramétrable par institution et type d'objet. Une même personne ne doit pas approuver une opération interdite par les règles de séparation des tâches configurées.

### 6.10 Rapports automatiques et exports

Générer, selon les données disponibles :
- fiche synthétique du projet ;
- document de conception et cadre logique ;
- plan de travail et calendrier ;
- budget prévisionnel et tableau de financement ;
- rapport mensuel, trimestriel, semestriel et annuel ;
- rapport d'avancement physique et financier ;
- rapport de suivi des indicateurs ;
- registre des risques ;
- note de synthèse décisionnelle ;
- rapport de clôture et capitalisation.

Formats prioritaires : DOCX, XLSX et PDF. Chaque rapport précise période, date de génération, périmètre, filtres, version des données, auteur et statut de validation. Les données non renseignées ne doivent jamais être inventées pour compléter un rapport.

### 6.11 Tableaux de bord décisionnels

Trois niveaux de consultation :
1. **Portefeuille national / central :** situation agrégée des projets autorisés, répartition sectorielle et territoriale, coûts, financements, avancement, retards et risques.
2. **Institutionnel :** projets d'un ministère ou organisme, résultats, dépenses, échéances, risques et décisions attendues.
3. **Projet :** activités, jalons, budget, dépenses, indicateurs, risques et actions correctives.

Les tableaux de bord doivent proposer filtres, période de référence, date de dernière mise à jour, définitions des indicateurs et accès aux données sources. Les agrégations respectent les habilitations et règles de confidentialité.

### 6.12 Assistant IA transversal

L'assistant est disponible dans chaque module avec le contexte du projet et les seules données auxquelles l'utilisateur a accès.

Fonctions autorisées :
- expliquer les champs et méthodes ;
- analyser les documents fournis ;
- résumer des sources avec références ;
- proposer des formulations d'objectifs et résultats ;
- suggérer des indicateurs, activités, calendriers, hypothèses budgétaires et risques ;
- détecter incohérences, doublons potentiels, données manquantes et valeurs atypiques ;
- préparer des rapports et notes de synthèse ;
- répondre à des questions sur les données autorisées ;
- proposer des mesures correctives en explicitant les limites.

**Garde-fous obligatoires :**
- Les propositions IA sont clairement étiquetées et séparées des données validées.
- Chaque fait documentaire présenté comme tel renvoie à une source disponible.
- L'assistant indique lorsqu'il ne dispose pas d'éléments suffisants.
- Il ne fabrique pas de chiffres, références, textes réglementaires, dépenses ou preuves.
- Il ne modifie pas directement une donnée officielle, un budget approuvé, une cible, un statut, une décision ou un rapport validé.
- Toute insertion proposée passe par une prévisualisation et une action explicite d'un utilisateur habilité.
- Toute validation est journalisée avec identité, date, version et contenu accepté.
- Les documents confidentiels ne sont envoyés à un fournisseur IA externe qu'après autorisation institutionnelle et paramétrage contractuel / technique approprié.
- Les données utilisées par l'IA sont limitées au périmètre d'accès de l'utilisateur.
- Prévoir une option de fournisseur configurable et une possibilité de désactivation par institution ou module.
- Journaliser modèle, version, date, type de requête et références utilisées, sans exposer inutilement des données sensibles dans les journaux.

### 6.13 Validation humaine et traçabilité

États de contenu : Brouillon, Proposition IA, À vérifier, Soumis à revue, Validé, Rejeté, Archivé. Ces états sont adaptés selon l'objet métier.

Chaque validation doit conserver :
- l'objet et sa version ;
- le validateur et son rôle ;
- date et heure ;
- décision et commentaire ;
- éventuelles pièces justificatives ;
- historique des versions précédentes.

Un contenu validé ne peut être modifié silencieusement : une nouvelle version est créée et soumise au circuit approprié.

## 7. Modèle de données conceptuel

Entités principales proposées :
- Organization, OrganizationalUnit, User, Role, Permission, Membership.
- Portfolio, Program, Project, ProjectVersion, ProjectLocation, BeneficiaryGroup.
- SourceDocument, DocumentVersion, ExtractedPassage, EvidenceReference.
- Problem, Need, Stakeholder, SWOTItem.
- Objective, Outcome, Output, Activity, Task, Deliverable, Milestone, Dependency.
- LogicalFramework, Indicator, IndicatorTarget, IndicatorObservation, VerificationSource.
- Budget, BudgetLine, FundingSource, Commitment, Expenditure, BudgetRevision.
- Risk, Issue, MitigationAction, CorrectiveAction.
- ResponsibilityAssignment, RACIEntry, Decision, ApprovalWorkflow, ApprovalEvent.
- Report, DashboardDefinition, Notification.
- AIInteraction, AIProposal, HumanReview, AuditEvent.

Les relations, contraintes, index et règles de suppression seront formalisés dans les migrations de base de données. Les données financières et les observations d'indicateurs doivent être historisées.

## 8. Architecture technique cible

Conserver la base technologique existante tant que les tests et besoins ne justifient pas un changement :
- Frontend : Next.js, React et TypeScript.
- Backend : FastAPI et Pydantic.
- ORM : SQLAlchemy.
- Base de données : PostgreSQL pour les environnements partagés ; SQLite uniquement pour les tests locaux simples.
- Migrations : Alembic.
- Documents : stockage privé avec métadonnées en base ; accès via API autorisée.
- Traitements asynchrones : file de tâches à sélectionner au moment du lot concerné.
- Recherche documentaire : PostgreSQL plein texte au départ ; extension vectorielle uniquement après validation des besoins.
- IA : couche d'abstraction fournisseur / modèle, afin de ne pas lier le métier à un seul fournisseur.
- Exports : bibliothèques dédiées DOCX, XLSX et PDF.
- Déploiement : Docker et configuration par environnement.
- Tests : Pytest pour backend ; tests TypeScript / composants et tests end-to-end pour frontend.

Architecture logique : interface → API sécurisée → services métier → base relationnelle / stockage documentaire → services d'analyse et d'IA → rapports et tableaux de bord.

Les règles métier et calculs critiques résident côté backend, pas uniquement dans le navigateur.

## 9. Sécurité, confidentialité et conformité

- Authentification robuste et gestion des sessions.
- Autorisation côté serveur sur chaque ressource et chaque action.
- Isolation logique des organisations et périmètres.
- Chiffrement des communications et protection des secrets par variables d'environnement / gestionnaire de secrets.
- Aucun secret réel dans Git.
- Validation des types, tailles et contenus des fichiers ; stockage hors répertoire public.
- Protection contre accès direct non autorisé aux documents.
- Sauvegardes et procédure de restauration testée.
- Journal d'audit non modifiable par les utilisateurs métier.
- Politique de conservation, archivage et suppression contrôlée.
- Données fictives ou anonymisées dans les environnements de test.
- Analyse des dépendances et mises à jour de sécurité.
- Revue des exigences légales et institutionnelles applicables avant déploiement.

## 10. Exigences non fonctionnelles

- Interface responsive et utilisable sur ordinateur, tablette et mobile.
- Français comme langue initiale ; architecture préparée pour d'autres langues si besoin.
- Performance mesurée sur jeux de données représentatifs.
- Pagination et filtres côté serveur pour les listes importantes.
- Disponibilité et sauvegardes définies selon l'environnement cible.
- Accessibilité et lisibilité des tableaux et formulaires.
- Messages d'erreur compréhensibles et journalisation technique.
- API documentée et versionnée.
- Tests automatisés pour les calculs, autorisations, validations et transitions de statut.
- Maintenabilité : séparation claire des routes, services, modèles, schémas et composants.

## 11. Indicateurs de réussite du produit

- Pourcentage de projets disposant d'une fiche complète.
- Pourcentage de projets avec cadre logique validé.
- Pourcentage d'activités associées à un responsable et à une échéance.
- Part des lignes budgétaires reliées à une activité.
- Taux de mise à jour des indicateurs dans les délais.
- Part des dépenses disposant d'une pièce justificative.
- Part des risques critiques avec plan de réponse.
- Délai de production d'un rapport périodique.
- Taux d'anomalies critiques détectées avant validation.
- Taux de propositions IA acceptées, modifiées ou rejetées, à des fins d'amélioration et sans transformer ces statistiques en mesure automatique de performance individuelle.

Les définitions, dénominateurs et périodes de calcul de ces indicateurs doivent être documentés.

## 12. Priorités du MVP

Le MVP doit être utilisable sur un périmètre pilote restreint et des données fictives ou autorisées.

1. Authentification et rôles essentiels.
2. Organisations et périmètres d'accès.
3. Création et consultation du portefeuille.
4. Fiche projet et cycle de vie contrôlé.
5. Cadre logique minimal.
6. Activités, responsables, jalons et calendrier initial.
7. Budget prévisionnel simple.
8. Indicateurs et observations avec sources.
9. Registre des risques.
10. Tableau de bord projet et portefeuille élémentaire.
11. Assistant IA limité à l'analyse et aux propositions avec validation humaine.
12. Génération d'une fiche projet et d'un rapport de suivi.
13. Journal d'audit et tests de sécurité essentiels.

Les dépenses réelles avancées, workflows multi-niveaux complexes, tableaux de bord nationaux avancés et analyses IA plus poussées peuvent suivre après validation du MVP.

## 13. Critères de recette générale

La V2 ne peut être déclarée prête pour un pilote que si :
- les scénarios fonctionnels prioritaires passent ;
- les autorisations sont testées pour chaque rôle ;
- un utilisateur ne peut pas accéder aux projets d'un autre périmètre sans droit ;
- les calculs budgétaires et taux d'indicateurs sont couverts par des tests ;
- les modifications et validations sont historisées ;
- l'assistant IA ne peut pas valider ni écrire directement dans les données officielles ;
- les propositions IA sont présentées comme propositions et nécessitent une action humaine ;
- les rapports reflètent les données réellement enregistrées ;
- les sauvegardes et restaurations sont documentées et testées ;
- aucune clé ou donnée confidentielle n'est présente dans le dépôt ;
- la documentation d'installation, d'administration et d'utilisation est à jour.

## 14. Hypothèses et décisions à confirmer avant production

- Institutions pilotes et structure exacte des organisations.
- Référentiel officiel des secteurs, programmes et territoires.
- Vocabulaire financier officiel à utiliser pour engagement, liquidation et paiement.
- Circuits d'approbation et délégations de signature.
- Devise(s), exercice(s) budgétaire(s) et règles d'arrondi.
- Hébergement, localisation des données et politique de sauvegarde.
- Fournisseur IA autorisé, modalités contractuelles et politique de données.
- Durées de conservation des documents et journaux.
- Formats institutionnels des rapports et modèles officiels.

Ces décisions ne doivent pas être inventées par l'équipe de développement. Elles feront l'objet d'une validation métier avant leur implémentation.

## 15. Gouvernance du développement

- Le présent cahier des charges est la référence fonctionnelle V2 après validation.
- Chaque lot possède une issue ou une tâche, une branche dédiée, des critères d'acceptation et des tests.
- Le développement s'effectue hors de `main`.
- Chaque lot est présenté en Pull Request vers `main`.
- Aucune fusion n'est réalisée sans validation explicite du propriétaire du projet.
- Les secrets et données réelles ne sont jamais utilisés dans les tests.
- Une fonctionnalité non terminée est indiquée comme telle dans l'interface et la documentation.

**Règle absolue : aucune modification directe de `main`, aucune fusion automatique et aucune mise en production sans validation explicite.**
