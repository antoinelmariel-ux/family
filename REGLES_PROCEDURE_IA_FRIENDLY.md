# Règles de revue d’une procédure IA Friendly

Ce document extrait les règles actuellement prévues dans l’outil. Il peut servir de grille de revue pour adapter une procédure afin qu’elle soit plus facilement exploitable par une IA, notamment dans un dispositif de génération augmentée par récupération (RAG).

## Principes de rédaction

Une procédure IA Friendly doit respecter les principes suivants :

- utiliser un format structuré, de préférence Markdown, avec des titres, des sous-titres, des listes et des métadonnées ;
- fournir des informations directement interprétables par l’IA ;
- aller droit au but et supprimer les informations parasites ou consommatrices de ressources ;
- éviter le flou et les ambiguïtés ;
- rapprocher le contenu des formulations que les utilisateurs adresseront au futur assistant, notamment grâce à une section de questions-réponses.

## Recommandations signalées pendant la rédaction

Ces recommandations sont affichées par l’outil pour aider le rédacteur. Elles n’empêchent pas l’export du document.

### Structurer chaque section

- Commencer chaque section par un résumé bref et concis.
- Utiliser une hiérarchie explicite de titres et de sous-titres.

> Fonctionnement actuel de l’outil : un rappel est associé à chaque titre de niveau 1 à 4.

### Introduire et relier les listes

- Faire précéder chaque liste d’une phrase introductive non vide terminée par un deux-points.
- Ajouter une transition claire entre les étapes ou les éléments d’une liste.
- Privilégier des listes simples et éviter les listes à plusieurs niveaux.

> Fonctionnement actuel de l’outil : toute liste à puces ou numérotée reçoit le conseil relatif à la transition. L’absence d’un élément précédent dont le texte se termine par un deux-points déclenche en plus le conseil relatif à l’introduction.

### Lever les ambiguïtés

- Préciser le référent des pronoms afin que chaque phrase reste compréhensible hors contexte.
- Remplacer autant que possible les formulations telles que « il », « elle », « ils », « elles » ou « on » par le nom précis de l’acteur, de l’objet ou de l’étape concernée.
- Vérifier la cohérence entre le corps de la procédure et sa section de définitions.

> Fonctionnement actuel de l’outil : les pronoms recherchés dépendent de la langue sélectionnée dans l’interface.

### Documenter les acronymes

- Développer ou documenter tout acronyme.
- Ajouter l’acronyme à la base partagée lorsqu’il doit être réutilisé.
- Employer une terminologie cohérente dans toute la procédure.

> Fonctionnement actuel de l’outil : tout groupe d’au moins deux lettres majuscules est considéré comme un acronyme. Une recommandation apparaît si ce groupe n’est pas présent dans la base des acronymes chargée par l’outil.

### Définir les termes mis en évidence

- Définir dans la section « Définition » tout terme signalé comme terme métier.
- Utiliser la même graphie dans le contenu et dans la définition pour éviter les incohérences.

> Fonctionnement actuel de l’outil : un terme en italique situé hors de la section de définitions est contrôlé. S’il ne correspond à aucun terme extrait de cette section, l’outil demande de vérifier qu’il y est défini.

## Règles bloquant l’export

L’export est impossible tant qu’au moins une des situations suivantes est détectée :

- un émoji est présent dans le contenu de la procédure ou dans les questions-réponses ;
- une image est insérée dans la procédure ;
- un lien URL est inséré dans la procédure ;
- un tableau est inséré dans la procédure ;
- une pseudo-liste saisie comme du texte brut avec `-` ou `*` est présente au lieu d’une liste créée avec la barre d’édition.

Pour corriger le dernier point, convertir chaque pseudo-liste en liste à puces ou en liste numérotée à l’aide des commandes de l’éditeur.

## Contenu attendu avant export

Avant d’exporter, effectuer la revue suivante :

- compléter les métadonnées afin de préciser le périmètre et le contexte de la procédure ;
- organiser le contenu opérationnel avec des sections clairement titrées ;
- ajouter une courte introduction au début de chaque section et avant chaque liste ;
- expliciter les acteurs, les objets, les acronymes et les termes métier ;
- supprimer les images, tableaux, liens URL, émojis et éléments purement décoratifs ;
- conclure par des questions explicites accompagnées de réponses précises et contextualisées ;
- traiter tous les avertissements bloquants avant de lancer l’export Markdown ou PDF.

## Grille de contrôle rapide

- [ ] Les métadonnées définissent le contexte et le périmètre.
- [ ] Le document est structuré avec des titres et des sous-titres.
- [ ] Chaque section commence par un résumé bref.
- [ ] Chaque liste est introduite par une phrase terminée par un deux-points.
- [ ] Les transitions entre les étapes sont explicites.
- [ ] Les pronoms ont un référent non ambigu.
- [ ] Tous les acronymes sont documentés dans la base partagée.
- [ ] Tous les termes métier en italique figurent dans la section de définitions.
- [ ] Le document ne contient ni émoji, ni image, ni lien URL, ni tableau.
- [ ] Toutes les listes sont créées avec les fonctions de mise en forme de l’éditeur.
- [ ] Une section de questions-réponses précises et contextualisées est présente.
