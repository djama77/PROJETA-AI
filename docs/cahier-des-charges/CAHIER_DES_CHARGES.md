# Cahier des charges fonctionnel et technique – PROJETA AI

**Intitulé :** Plateforme intelligente de conception, de planification et de gestion de projets  
**Version :** spécification initiale détaillée  
**Statut :** document de cadrage à enrichir et valider avant le développement applicatif.

## Préambule

Le présent cahier des charges définit les besoins fonctionnels, méthodologiques, techniques et organisationnels de PROJETA AI. Il constitue le document de référence pour concevoir une plateforme d'aide au montage, à la planification, à la structuration et au suivi des projets.

PROJETA AI est un projet indépendant. Il ne doit pas être confondu avec GPAI ni avec les autres dépôts ou outils déjà utilisés. Son objectif est de transformer les fondements de la gestion de projet en un parcours de travail guidé, cohérent, vérifiable et documenté.

La plateforme doit accompagner l'utilisateur depuis l'identification d'un problème ou d'une opportunité jusqu'à la production d'un dossier de projet structuré. Elle doit contrôler la cohérence entre le diagnostic, les objectifs, les résultats, les activités, les ressources, le calendrier, le budget, les risques et les indicateurs.

Les documents importés constituent des sources de travail. La plateforme doit en analyser le contenu, en extraire les informations utiles, conserver leur provenance et distinguer les faits documentés, les hypothèses, les estimations et les propositions générées par l'intelligence artificielle.

## 1. Présentation générale du projet

### 1.1. Identité
- **Nom du dépôt et de la plateforme :** PROJETA-AI.
- **Intitulé complet :** PROJETA AI – Plateforme intelligente de conception, de planification et de gestion de projets.
- **Nature :** application web assistée par intelligence artificielle, destinée aux professionnels, étudiants, porteurs de projets, organisations et institutions.

### 1.2. Vision
Mettre à disposition un assistant numérique méthodologique qui aide à concevoir des projets réalistes, cohérents, structurés et évaluables, en s'appuyant sur les principes reconnus de la gestion de projet et sur les documents de référence fournis par les utilisateurs.

### 1.3. Objectif général
Développer une plateforme intelligente capable de guider l'utilisateur dans les principales étapes du cycle de vie d'un projet, de l'analyse initiale à la planification, à la budgétisation, au suivi-évaluation et à la production des documents.

### 1.4. Objectifs spécifiques
- Structurer les projets selon une démarche méthodologique progressive.
- Analyser les documents PDF, Word, Excel, PowerPoint et texte selon les capacités techniques retenues.
- Réaliser un diagnostic contextuel, territorial, sectoriel et institutionnel à partir des sources disponibles.
- Identifier les problèmes, leurs causes, leurs conséquences, les besoins et les parties prenantes.
- Formuler des objectifs spécifiques, mesurables, atteignables, réalistes et définis dans le temps.
- Construire une logique d'intervention, un cadre logique et, lorsque pertinent, une théorie du changement.
- Décomposer les projets en composantes, activités, tâches et livrables au moyen d'une WBS/SDP.
- Élaborer un calendrier, un diagramme de Gantt et des jalons.
- Estimer les ressources et construire un budget transparent.
- Identifier, analyser et traiter les risques.
- Définir les responsabilités, la gouvernance et la coordination.
- Construire un dispositif de suivi-évaluation fondé sur des indicateurs vérifiables.
- Générer des documents professionnels exportables et conserver l'historique des versions.
- Contrôler la cohérence interne et signaler les informations manquantes, contradictoires ou non justifiées.

## 2. Référentiel méthodologique de gestion de projet

La plateforme ne doit pas se limiter à produire du texte : elle doit guider les décisions et vérifier les liens logiques entre les composantes du projet.

### 2.1. Cycle de vie du projet
1. Identification de l'idée, du problème ou de l'opportunité.
2. Analyse du contexte et diagnostic.
3. Étude des besoins et des parties prenantes.
4. Analyse de faisabilité et choix de l'option d'intervention.
5. Conception et formulation du projet.
6. Planification des activités, ressources, calendrier et budget.
7. Mise en œuvre et coordination.
8. Suivi, contrôle, évaluation et capitalisation.
9. Clôture et appréciation de la durabilité des résultats.

### 2.2. Analyse du problème
- Formuler précisément le problème central.
- Identifier les causes directes et indirectes.
- Identifier les conséquences.
- Construire, si utile, un arbre à problèmes.
- Vérifier la cohérence entre le problème et les besoins identifiés.

### 2.3. Analyse des besoins
- Identifier les groupes concernés.
- Distinguer besoins exprimés, observés et documentés.
- Analyser les écarts entre situation actuelle et situation souhaitée.
- Hiérarchiser les besoins selon leur importance, urgence et faisabilité des réponses.

### 2.4. Parties prenantes
Identifier bénéficiaires, institutions, partenaires, prestataires, financeurs et autres acteurs. Analyser leurs intérêts, attentes, influence et contribution potentielle. Définir les modalités de participation et de communication et produire une matrice des parties prenantes.

### 2.5. Objectifs SMART
- **Spécifiques :** décrire clairement le changement recherché.
- **Mesurables :** pouvoir être suivi au moyen d'indicateurs.
- **Atteignables :** tenir compte des capacités et moyens disponibles.
- **Réalistes :** être cohérents avec le contexte et les contraintes.
- **Temporellement définis :** comporter une échéance ou une période.

### 2.6. Analyse SWOT
Analyser les forces et faiblesses internes, les opportunités et menaces externes. Relier explicitement les constats SWOT aux choix de conception.

### 2.7. Cadre logique et théorie du changement
Définir l'objectif global ou impact visé, l'objectif spécifique ou effet attendu, les résultats, les activités, les indicateurs objectivement vérifiables, les sources de vérification et les hypothèses. Expliquer les liens de causalité entre activités, produits, effets et impact.

### 2.8. Structure de découpage WBS/SDP
Décomposer hiérarchiquement le projet en composantes, lots de travail, activités et tâches. Attribuer un identifiant à chaque élément, définir les livrables et critères d'achèvement, et vérifier que les activités nécessaires sont prises en compte.

### 2.9. Planification et Gantt
Définir durées et dates prévisionnelles, dépendances entre tâches, jalons et étapes de validation. Présenter le calendrier sous forme de tableau et de Gantt. Permettre de réviser les dates et de suivre les écarts.

### 2.10. Budget et ressources
Identifier les ressources humaines, matérielles, techniques et financières. Calculer quantités, coûts unitaires et coûts totaux. Ventiler par activité, composante, période et catégorie de dépense. Expliciter hypothèses de calcul et contributions. Contrôler la cohérence entre activités, calendrier et budget.

### 2.11. Gestion des risques
Identifier les risques internes et externes, évaluer probabilité et impact, classer les risques par criticité, définir prévention, atténuation et réponses, et désigner un responsable pour chaque risque.

### 2.12. Suivi-évaluation
Définir les indicateurs de réalisation, de résultat et, lorsque pertinent, d'impact. Préciser valeurs de référence, cibles, sources de vérification, périodicité et responsables de collecte et d'analyse. Organiser tableaux de bord et rapports périodiques.

## 3. Modules fonctionnels

### 3.1. Création et identification du projet
Créer un projet avec identifiant unique ; renseigner titre, secteur, zone géographique, porteur, partenaires éventuels et date ; décrire idée, problème ou opportunité ; définir le stade d'avancement (idée, diagnostic, conception, planification, mise en œuvre ou clôture). Autoriser l'enregistrement progressif.

### 3.2. Analyse documentaire
Permettre l'import de PDF, DOCX, XLSX, PPTX et TXT selon les capacités retenues. Extraire texte, tableaux et métadonnées accessibles. Classer les documents par projet, catégorie, institution, date et type. Rechercher des informations, produire des synthèses thématiques et signaler les passages utiles. Associer chaque information à son document d'origine et, si possible, à une page ou section. Distinguer contenu source et interprétation de l'IA. Ne jamais inventer référence, statistique, auteur ou citation.

### 3.3. Diagnostic territorial et sectoriel
Décrire la zone d'intervention et le secteur ; présenter les données démographiques, économiques, sociales, institutionnelles et territoriales disponibles ; identifier contraintes, ressources, opportunités et dynamiques locales ; produire tableaux, graphiques et synthèses à partir des seules données disponibles ; indiquer limites, dates, périmètres et sources ; autoriser l'ajout de données et fichiers statistiques.

### 3.4. Analyse du problème et des besoins
Décrire le problème central, ses causes et conséquences ; organiser les besoins et les groupes concernés ; distinguer constats établis, hypothèses et informations à collecter ; produire une synthèse du diagnostic et un arbre à problèmes lorsque pertinent.

### 3.5. Analyse des parties prenantes
Créer une fiche par acteur ; enregistrer rôle, intérêt, influence, attentes, ressources et niveau de participation ; produire une matrice pouvoir/intérêt et un plan de communication.

### 3.6. Faisabilité et options
Examiner les dimensions technique, institutionnelle, organisationnelle, sociale, environnementale et financière selon la nature du projet. Comparer les options d'intervention, expliciter les critères et les limites, et signaler les études complémentaires nécessaires.

### 3.7. Objectifs, résultats et logique d'intervention
Aider à formuler et contrôler les objectifs SMART ; définir résultats et livrables ; relier objectifs, résultats et activités ; construire le cadre logique et, lorsque pertinent, la théorie du changement.

### 3.8. Planification opérationnelle
Créer composantes, activités, tâches, responsables, durées, dépendances, jalons et livrables. Générer une WBS/SDP et un calendrier de type Gantt. Signaler les tâches sans responsable ou sans durée.

### 3.9. Budget et financement
Saisir quantités, unités, coûts unitaires, coûts totaux, sources et périodes de financement. Produire des synthèses par activité, composante, catégorie et année. Rendre visibles les hypothèses de calcul et les éléments non chiffrés.

### 3.10. Risques
Créer un registre des risques avec description, catégorie, probabilité, impact, criticité, mesures, responsable et statut. Permettre le suivi et la mise à jour.

### 3.11. Gouvernance et responsabilités
Définir organes de pilotage, coordination, équipes et partenaires. Produire une matrice RACI et un schéma de gouvernance. Clarifier les responsabilités de validation.

### 3.12. Suivi-évaluation
Définir indicateurs, définitions, unités, valeurs de référence, cibles, sources, fréquences et responsables. Distinguer indicateurs de réalisation, de résultat et d'impact. Produire tableaux de bord et canevas de rapports.

### 3.13. Contrôle qualité et cohérence
Contrôler les liens entre diagnostic, problème, objectifs, résultats, activités, calendrier, ressources, budget, risques et indicateurs. Détecter les champs incomplets, contradictions, doublons et hypothèses non signalées. Générer une liste d'observations et de points à valider.

### 3.14. Génération documentaire
Générer progressivement une note conceptuelle, fiche projet, document de projet, cadre logique, WBS, calendrier, budget, registre des risques, plan de suivi-évaluation et rapport. Prévoir des exports Word et Excel, puis PDF selon les capacités retenues. Les documents doivent être lisibles, structurés et cohérents avec les données validées.

## 4. Espace utilisateur et gestion documentaire
Prévoir un tableau de bord, une liste de projets, des espaces de travail, une bibliothèque documentaire, un classement par projet et catégorie, un historique des versions et des validations. Les documents et données d'un utilisateur ne doivent pas être accessibles à un autre sans autorisation explicite.

## 5. Intelligence artificielle
L'IA intervient comme assistant méthodologique et non comme autorité de validation. Elle peut aider à analyser, reformuler, proposer et contrôler. Elle doit :
- s'appuyer sur les documents et données disponibles ;
- citer les sources internes utilisées ;
- signaler lorsqu'une information est absente ;
- séparer faits, hypothèses, estimations et propositions ;
- poser des questions lorsque les informations nécessaires manquent ;
- ne jamais fabriquer de références ou de données ;
- laisser à l'utilisateur la validation des contenus.

Des agents spécialisés pourront être envisagés pour le diagnostic, la formulation, la planification, le budget, les risques, le suivi-évaluation et le contrôle qualité. Leur orchestration devra rester explicable et testable.

## 6. Architecture technique envisagée
Les choix suivants sont des pistes à confirmer :
- **Frontend :** React / Next.js et TypeScript.
- **Backend :** Python avec FastAPI.
- **Base de données :** PostgreSQL.
- **Recherche sémantique :** pgvector ou solution équivalente, après évaluation.
- **Extraction documentaire :** PyMuPDF, python-docx et openpyxl.
- **IA :** API de modèle ou modèle local, selon coût, sécurité et confidentialité.
- **Orchestration :** LangGraph ou équivalent.
- **Génération documentaire :** python-docx et openpyxl.
- **Déploiement :** Docker.
- **Tests backend :** Pytest ; tests frontend adaptés à la stack retenue.

Architecture logique : interface web, API, services métier, base de données, stockage documentaire, index de recherche, service IA et service de génération de livrables.

## 7. Organisation indicative du dépôt
- `frontend/` : interface utilisateur.
- `backend/` : API et services.
- `database/` : schémas et migrations.
- `docs/` : cahier des charges, architecture et guides.
- `templates/` : modèles de documents.
- `examples/` : projets de démonstration non sensibles.
- `scripts/` : scripts de développement et maintenance.
- `tests/` : tests automatisés.

## 8. Exigences non fonctionnelles
- Interface claire, progressive et en français pour la première version.
- Accessibilité et ergonomie pour utilisateurs techniques et non techniques.
- Sécurité des comptes, projets et documents.
- Confidentialité, contrôle d'accès et sauvegardes.
- Traçabilité des modifications et validations.
- Performance adaptée au volume documentaire retenu.
- Maintenabilité, modularité et documentation du code.
- Tests automatisés des calculs et règles métier.
- Gestion des erreurs et signalement des fonctions indisponibles.

## 9. Cas pratique de référence : Ali-Sabieh
Un cas d'étude pourra être utilisé pour éprouver les fonctionnalités : conception d'un projet d'accompagnement à l'insertion économique des jeunes dans la région d'Ali-Sabieh, en cohérence avec le PND ADEEG 2025–2030. Les sources envisageables comprennent le PND ADEEG, les données RGPH-3 2024, EDAM5-IS, les publications INSTAD et les informations institutionnelles pertinentes. Toute donnée devra être vérifiée, datée et attribuée à sa source. Les valeurs non documentées devront être présentées comme hypothèses ou besoins d'information, jamais comme statistiques officielles.

## 10. Phasage de développement
1. **Cadrage :** consolider besoins, parcours et règles méthodologiques.
2. **Socle technique :** interface, backend, base de données, authentification, projets et versions.
3. **Gestion documentaire :** téléversement sécurisé, extraction, indexation et recherche.
4. **Modules méthodologiques :** diagnostic, besoins, objectifs, cadre logique, WBS, calendrier, budget, risques, gouvernance et suivi-évaluation.
5. **IA :** assistant guidé, agents spécialisés et contrôles de fiabilité.
6. **Livrables :** tableaux de bord et génération Word/Excel/PDF.
7. **Tests et pilote :** sécurité, tests utilisateurs, documentation et mise en service progressive.

## 11. Critères de validation et tests d'acceptation
| Domaine | Critère d'acceptation |
|---|---|
| Création d'un projet | L'utilisateur peut créer, enregistrer, retrouver et modifier un projet. |
| Import documentaire | Un fichier autorisé peut être importé, classé et consulté. |
| Extraction et références | Les extraits sont reliés à leur source ; les informations absentes sont signalées. |
| Diagnostic | Le module distingue constats documentés, hypothèses et informations manquantes. |
| Objectifs et résultats | Les objectifs sont vérifiables au regard des critères SMART et reliés aux résultats. |
| Cadre logique | Les liens objectifs-résultats-activités-indicateurs-hypothèses sont visibles et modifiables. |
| Planification | Les activités sont décomposables, ordonnables et présentées dans un calendrier. |
| Budget | Les montants sont calculés correctement à partir des quantités et coûts unitaires. |
| Risques | Les risques sont classés et associés à des mesures et responsables. |
| Suivi-évaluation | Les indicateurs disposent d'une définition, source, fréquence et cible lorsque disponibles. |
| Cohérence | Le système détecte les incohérences méthodologiques prévues. |
| Export | Les documents exportés sont lisibles et cohérents avec les données validées. |
| Sécurité | Les droits d'accès et la protection des données sont testés. |
| Historique | Les modifications et versions peuvent être consultées. |

## 12. Livrables attendus
- Dépôt GitHub PROJETA-AI structuré et documenté.
- Application web correspondant au périmètre validé.
- Interface utilisateur en français pour la première version.
- Backend et base de données documentés.
- Modules de gestion des projets et documents.
- Modules méthodologiques de conception et planification.
- Assistant IA avec règles de fiabilité et traçabilité.
- Modèles Word et Excel.
- Tests automatisés et scénarios de validation.
- Documentation d'installation, configuration et utilisation.
- Jeu de données de démonstration non sensible.
- Exemple complet de projet de référence servant aux tests.

## 13. Périmètre et priorités de la première version

### 13.1. MVP prioritaire
1. Création et gestion des projets.
2. Import et classement de documents.
3. Extraction et recherche dans les documents.
4. Assistant guidé pour diagnostic, objectifs et résultats.
5. Construction initiale du cadre logique.
6. Planification des activités et calendrier.
7. Budget prévisionnel simple.
8. Registre des risques.
9. Génération d'une fiche projet et d'un dossier Word de base.
10. Contrôle élémentaire de cohérence et traçabilité des sources.

### 13.2. Versions ultérieures
Gantt interactif avancé et dépendances complexes ; tableaux de bord d'exécution ; collaboration multi-organisations ; connecteurs externes ; analyses sectorielles et territoriales enrichies ; gestion de portefeuille ; rapports périodiques et alertes automatisés.

### 13.3. Hors périmètre initial
La première version ne remplace ni les décisions du chef de projet, ni les validations institutionnelles, ni les études de terrain, expertises sectorielles ou procédures officielles de financement. Elle fournit une aide méthodologique et documentaire ; la validation demeure humaine.

## 14. Principes directeurs et conditions de réussite
- **Conformité méthodologique :** chaque module correspond à une étape ou un outil identifiable de gestion de projet.
- **Progressivité :** avancer étape par étape et pouvoir revenir sur les sections précédentes.
- **Traçabilité :** relier chaque donnée importante à une source ou l'identifier comme hypothèse.
- **Contrôle humain :** aucune proposition IA ne devient une donnée validée sans vérification.
- **Cohérence :** relier objectifs, résultats, activités, ressources, délais, budgets et indicateurs.
- **Adaptabilité :** ajuster les modèles aux secteurs, territoires, institutions et types de projets.
- **Lisibilité :** produire des livrables compréhensibles.
- **Confidentialité :** protéger documents et données de chaque utilisateur.
- **Développement progressif :** tester et documenter chaque fonctionnalité.
- **Indépendance :** maintenir un dépôt autonome, avec son identité, sa documentation et ses versions.

## 15. Références d'inspiration et benchmark
Ces projets sont des références fonctionnelles et techniques à étudier. PROJETA AI ne doit pas copier leur code, identité visuelle ou documentation sans respecter les licences et conditions applicables.
- [IOM Project Proposal Generator](https://github.com/iom/proposal_drafter) : inspiration pour la rédaction structurée de propositions et l'assistance par agents IA.
- [PlanExe2](https://github.com/PlanExeOrg/PlanExe2) : inspiration pour la planification, la décomposition du travail, les échéanciers, les risques et l'analyse critique.
- [OpenProject](https://github.com/opf/openproject) : inspiration pour la gestion opérationnelle, les tâches, échéances, responsabilités et tableaux de bord.

## 16. Consignes de développement avec GitHub Copilot
- Lire intégralement le cahier des charges avant toute génération de code.
- Analyser le dépôt et proposer une architecture cohérente avant de créer les fichiers applicatifs.
- Ne pas développer toute la plateforme en une seule demande.
- Construire les fonctionnalités par petites étapes indépendantes et testables.
- Pour chaque fonctionnalité, préciser fichiers créés ou modifiés, dépendances et commandes de test.
- Ne pas supprimer ou remplacer de fichiers existants sans expliquer la raison et obtenir une validation si le changement est destructif.
- Écrire des tests pour les règles de calcul, validations et traitements documentaires.
- Mettre à jour README et documentation après chaque étape importante.
- Ne pas inclure de clés API, mots de passe, données personnelles ou documents confidentiels dans le dépôt.
- Signaler clairement les fonctions simulées, incomplètes ou nécessitant une configuration externe.

## 17. Glossaire
- **Activité :** action planifiée permettant de produire un résultat.
- **Bénéficiaire :** personne ou groupe auquel le projet entend apporter un bénéfice.
- **Cadre logique :** matrice reliant objectifs, résultats, activités, indicateurs, sources de vérification et hypothèses.
- **Gantt :** représentation graphique du calendrier des activités.
- **Indicateur :** variable définie permettant de mesurer une réalisation, un résultat ou un changement.
- **Jalon :** point de contrôle ou événement important dans le calendrier.
- **Partie prenante :** acteur concerné par le projet ou capable de l'influencer.
- **RACI :** matrice de clarification des rôles : responsable, approbateur, consulté, informé.
- **Risque :** événement incertain susceptible d'affecter les objectifs du projet.
- **SMART :** critères de formulation d'objectifs spécifiques, mesurables, atteignables, réalistes et temporellement définis.
- **Suivi-évaluation :** collecte, analyse et utilisation d'informations sur l'avancement et les résultats.
- **WBS/SDP :** structure de découpage hiérarchique du projet en éléments de travail.

## Conclusion

PROJETA AI doit devenir un outil méthodologique complet, et non un simple générateur automatique de textes. Sa valeur repose sur l'accompagnement progressif de l'utilisateur, l'exploitation rigoureuse des documents, l'application des fondements de la gestion de projet, le contrôle de cohérence et la production de livrables vérifiables.

Le développement doit commencer par un socle fonctionnel limité, puis intégrer progressivement les modules décrits. Chaque étape doit être documentée, testée et validée avant le passage à la suivante. Ce cahier des charges constitue la base de référence pour la création du dépôt, la préparation des tâches de développement et le pilotage des évolutions futures.
