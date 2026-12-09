# THE INTEGRITY HUNT — Plan de projet

**Où se cache le risque ?** · Jeu d'observation anticorruption · LFB

> Plan établi à partir du brief (`brief/BRIEF.md`). Les durées sont des **ordres de grandeur à confirmer** avec les intervenants (illustrateur, Compliance) : je ne dispose ni du budget, ni de l'équipe, ni du calendrier interne.

---

## 1. Points bloquants à trancher d'abord

Ces sujets conditionnent tout le reste. Je n'ai pas les réponses : elles doivent venir du LFB.

| # | Question | Pourquoi c'est bloquant | Responsable pressenti |
|---|---|---|---|
| Q1 | **Quelle date de mise en ligne ?** La Journée internationale de lutte contre la corruption est le **9 décembre**, soit dans 6 jours (nous sommes le 3 décembre 2026). | Une illustration de 120 à 180 personnages en 8 000 à 12 000 px, réalisée à la main, demande plusieurs semaines. Elle ne peut pas être prête au 9 décembre 2026. Il faut choisir entre viser le 9 décembre 2027, retenir une autre date, ou lancer une version allégée (voir §9). | Sponsor / Compliance |
| Q2 | **Qui réalise l'illustration ?** Illustrateur professionnel, studio, ou production assistée par IA puis reprise manuelle ? | C'est le poste le plus long et le plus coûteux, et il fait le succès du projet. Je ne peux pas produire moi-même une illustration de qualité album à cette échelle. Je peux en revanche fournir le plan de composition, les fiches de scènes et une maquette filaire de remplacement. | Communication / Achats |
| Q3 | **Le Code de conduite anticorruption du LFB** : texte en vigueur, intitulés des sections, URL internes. | Chaque panneau renvoie à une section précise du Code. Je ne connais pas son contenu et je n'inventerai aucune référence. | Compliance |
| Q4 | **Ressources internes à lier** : dispositif d'alerte, contact Compliance, procédure cadeaux et invitations, procédure tiers et intermédiaires, procédure dons et mécénat, procédure relations avec les professionnels de santé, déclaration des conflits d'intérêts. | Ces liens sont obligatoires (§13 du brief), et le contenu des panneaux en dépend. | Compliance |
| Q5 | **Hébergement et parc de navigateurs** : intranet, SharePoint, serveur statique, diffusion par fichier ? Quelles versions de navigateurs sur les postes et les mobiles du LFB ? | Ces informations décident de l'architecture sans JavaScript (voir §5, option A ou B). Elles disent aussi si certains hébergeurs, comme SharePoint, réécrivent ou bloquent le HTML. | DSI |
| Q6 | **Budget, charte graphique et circuit de validation** (Compliance, Juridique, Communication interne, traduction EN). | Ces éléments fixent le planning et le nombre d'allers-retours possibles. | Sponsor |
| Q7 | **Droits sur l'illustration** : cession des droits patrimoniaux, et règles internes si des outils d'IA générative sont utilisés. | La propriété et l'usage du livrable en dépendent. Le point est à faire vérifier par le Juridique. | Juridique |

---

## 2. Objectifs et périmètre

**Objectif :** apprendre aux collaborateurs à repérer dix situations à risque de corruption dans une scène du quotidien, sous forme de jeu, avec un lien direct vers le Code de conduite.

**Dans le périmètre :**
- une illustration originale ;
- une page HTML/CSS sans JavaScript, en FR et en EN ;
- 10 panneaux pédagogiques ;
- une synthèse ;
- un mode solutions ;
- une version monofichier si possible ;
- une documentation de maintenance.

**Hors périmètre :**
- le suivi de progression persistant ;
- la collecte de données et le scoring ;
- un backend ;
- les statistiques d'usage, sauf si l'hébergeur les ajoute. À vérifier avec la DSI : le brief exclut toute collecte individuelle.

---

## 3. Organisation en lots

```
Lot 0  Cadrage ───────────────┐
Lot 1  Contenu pédagogique ───┼──► Lot 3 Production illustration ──┐
Lot 2  Composition & DA ──────┘                                    ├──► Lot 5 Intégration ──► Lot 6 Recette ──► Lot 7 Livraison
Lot 4  Développement front (sur maquette filaire) ─────────────────┘
```

Le développement front (lot 4) avance **en parallèle** de l'illustration, sur une maquette filaire qui a le même `viewBox`. L'illustration définitive vient ensuite remplacer l'image provisoire. Seules les coordonnées des zones sont alors à recaler.

### Lot 0 — Cadrage (S1)
- [ ] Obtenir les réponses Q1 à Q7.
- [ ] Désigner les responsables : chef de projet, référent Compliance, illustrateur, intégrateur, traducteur, valideurs.
- [ ] Fixer la date cible et retenir un scénario de planning (§9).
- [ ] Ouvrir le journal des décisions (§11).

### Lot 1 — Contenu pédagogique (S1 à S3)
- [ ] Adapter les 10 situations au Code de conduite du LFB : wording, section de référence, lien.
- [ ] Rédiger chaque panneau en FR, selon le gabarit ci-dessous.
- [ ] Rédiger les scènes leurres et leur message (§4.2), si l'option « fausses pistes » est retenue.
- [ ] Rédiger les textes d'interface : accueil, consignes, boutons, synthèse, message final, textes alternatifs.
- [ ] Faire valider par la Compliance, puis par le Juridique.
- [ ] Traduire en EN et faire valider.

**Gabarit d'un panneau :**

| Champ | Contenu |
|---|---|
| `id` | s01 … s10 |
| `titre` | Nom du risque (ex. « Le cadeau du fournisseur ») |
| `scene` | Ce que montre l'extrait, en 1 phrase. Sert aussi d'alternative textuelle. |
| `pourquoi` | Courte explication : 2 ou 3 phrases maximum. |
| `reflexe` | Le bon réflexe, formulé à l'impératif : 1 ou 2 actions. |
| `code_ref` | Intitulé et numéro de la section du Code. **À fournir par la Compliance.** |
| `code_url` | Lien interne |
| `contact` | Interlocuteur à solliciter : Compliance, manager, dispositif d'alerte. |

### Lot 2 — Composition et direction artistique (S2 à S4)
- [ ] Constituer un moodboard de références d'albums d'observation, sans reprendre de personnages existants.
- [ ] Dessiner le **plan de masse du campus** et le chemin de lecture (§4.1).
- [ ] Écrire les **fiches de scènes**, une par micro-scène, avec : zone, personnages, action, objets clés, catégorie (risque, leurre, humour ou ambiance).
- [ ] Constituer la **bible de personnages** : 120 à 180 silhouettes, avec la répartition métiers, âges, origines, tenues (blouses, EPI production, costumes, tenues de congrès) et le personnage récurrent.
- [ ] Rédiger le **cahier des pictogrammes** : les documents montrés à l'image restent sans texte (§4.3).
- [ ] Valider les dix scènes à risque au stade du crayonné, avec la Compliance : lisibilité de l'indice, justesse du message.

### Lot 3 — Production de l'illustration (S4 à S10 environ, selon l'illustrateur)
1. Crayonné global de la composition, puis validation.
2. Crayonné détaillé par zone, avec possibilité de travailler les zones séparément puis de les assembler (le brief l'autorise), puis validation.
3. Encrage.
4. Mise en couleur et texture papier.
5. Reprise manuelle des raccords et contrôle qualité (§7.1).
6. Exports :
   - le master, entre 8 000 et 12 000 px de large ;
   - la version web ;
   - les 10 extraits HD ;
   - les éventuels extraits des leurres.

### Lot 4 — Développement front (S2 à S6, en parallèle)
- [ ] **Spike technique de 2 jours** : prototyper les options A et B (§5.2) sur la maquette filaire, puis décider.
- [ ] Mettre en place la structure HTML sémantique, la CSS et le conteneur scrollable.
- [ ] Coder les zones interactives, les panneaux, la fermeture et le retour à la zone.
- [ ] Coder la synthèse (`details`/`summary`), le mode solutions et l'accès direct à la liste.
- [ ] Ajouter les options retenues : compteur, repères de scènes trouvées, indices, difficulté.
- [ ] Traiter l'accessibilité : clavier, focus visible, noms accessibles, contraste, `prefers-reduced-motion`.
- [ ] Écrire le script de génération : FR, EN et monofichiers (§6).

### Lot 5 — Intégration (environ 1 semaine après la livraison de l'illustration)
- [ ] Remplacer la maquette par l'illustration finale.
- [ ] Relever la **cartographie des zones** : polygones dans le repère du master, en pixels.
- [ ] Optimiser les images (§6.3) et générer les monofichiers.

### Lot 6 — Recette (environ 1 semaine)
Voir §8.

### Lot 7 — Livraison
Livrables du §15 du brief, plus la documentation de maintenance (`docs/MAINTENANCE.md`).

---

## 4. Conception du contenu de l'illustration

### 4.1 Plan de masse proposé (à valider en lot 2)

Le brief cite des zones qui n'apparaissent pas dans la liste de son §04 : service financier, direction commerciale internationale, bureaux administratifs. Elles sont ajoutées ici.

Le but est de **répartir les 10 situations sur toute la surface**. Aucune zone ne doit en concentrer deux. Le joueur doit pouvoir parcourir l'ensemble de l'image.

```
 ┌────────────────────────────────────────────────────────────────────────┐
 │  Bâtiment administratif en coupe (3–4 étages)   │  Centre de congrès   │
 │  ┌ Dir. commerciale internationale [08] ┐       │  scientifique [04]   │
 │  ├ Service financier [06]  │ Achats [01] ┤       │  (amphi, stands,     │
 │  ├ RH [02]  │ Bureaux admin [09]         ┤       │   poster session)    │
 │  └ Salles de réunion [05] │ Open space   ┘       │                      │
 │         Hall / accueil partenaires [07]           ├──────────────────────┤
 │                                                   │  Laboratoire R&D     │
 │  Allées, parvis, parking vélos — circulation [10] │                      │
 │  Restaurant d'entreprise + terrasse               │  Site de production  │
 │                                                   │                      │
 │  Quai logistique, camions, entrepôt [03] ─────────┴──────────────────────│
 └────────────────────────────────────────────────────────────────────────┘
```

**Principes :**
- **Points d'entrée du regard :** les zones riches mais « innocentes », comme le restaurant, le laboratoire ou le parvis, sont placées au centre et en bas de l'image. Les scènes à risque ne sont jamais au centre optique.
- **Densité homogène :** chaque zone contient au moins une scène leurre et une scène d'humour, pour que la présence de personnages ne signale pas à elle seule une situation à risque.
- **Taille des scènes à risque :** l'indice décisif doit rester lisible quand on zoome sur la version web. Ordre de grandeur à valider en test : **au moins 150 px** pour l'objet clé et **environ 500 à 900 px** pour la scène, sur un master de 10 000 px.

### 4.2 Appariement risque / leurre (suggestions à valider)

Chaque situation à risque a un **jumeau visuel normal** ailleurs dans l'image, conformément au §08 du brief.

| # | Situation à risque | Indice visuel, sans texte | Leurre proche visuellement |
|---|---|---|---|
| 01 | Cadeau du fournisseur, aux Achats | Paquet cadeau glissé sous le bureau ; à l'écran ou sur le bureau, 3 offres concurrentes avec logos fictifs différents | Pot d'anniversaire entre collègues, avec gâteau et cadeau ; ou fournisseur qui remet un échantillon technique étiqueté par un pictogramme |
| 02 | Recrutement de complaisance, aux RH | CV avec photo, plus un contrat portant le logo du partenaire ; poignée de main appuyée | Candidats qui attendent leur entretien en salle d'attente |
| 03 | Paiement de facilitation, en logistique | Liasse de billets à moitié sortie, colis bloqué, tampon « douane » sous forme de pictogramme | Chauffeur qui fait contrôler et tamponner ses documents de transport |
| 04 | Invitation inappropriée, au congrès | Billets avec pictogramme de stade ou d'opéra, tendus en marge d'un stand | Professionnel de santé au pupitre devant un public |
| 05 | Conflit d'intérêts, en salle de réunion | Photo de famille ou de vacances sur le téléphone ou le dossier du membre du jury, montrant le candidat | Réunion normale de sélection des fournisseurs ; voire, en contre-exemple vertueux, un collaborateur qui sort de la salle après avoir déclaré un lien (à valider) |
| 06 | Prestation fictive, au service financier | Facture avec un gros montant, et un classeur « livrables » vide ou transparent | Prestataire en train de réaliser effectivement une prestation, par exemple de maintenance ; documents contrôlés et validés |
| 07 | Don intéressé, à l'accueil des partenaires | Chèque géant ou enveloppe, plus un bon de commande montré en retour | Manager qui félicite un collaborateur, avec un trophée |
| 08 | Intermédiaire douteux, à la direction commerciale | Pictogramme « % » démesuré sur un document, carte du monde, geste « j'ai le bras long » | Visioconférence normale avec un partenaire étranger |
| 09 | Contournement des contrôles, aux bureaux admin | 3 demandes identiques au montant juste sous un seuil, ciseaux | Documents contrôlés et validés, avec tampon et signature |
| 10 | Silence, dans l'espace de circulation | Témoin qui observe une remise d'enveloppe ; un collègue fait « chut », le doigt sur la bouche | Collègues qui discutent à la machine à café |

**Option « fausses pistes » (recommandée) :** rendre aussi cliquables 10 à 20 scènes leurres. Elles ouvrent un panneau court du type « Rien d'anormal ici : un échantillon technique remis dans un cadre contractuel est une pratique normale ». Cela sert la pédagogie du §08 (le contexte compte). Cela évite aussi que la navigation clavier révèle directement les 10 réponses (§5.4).

### 4.3 Texte dans l'image et localisation
- Aucun mot dans l'illustration. On utilise des pictogrammes (%, €, billets, stade, tampon, globe), des logos fictifs et des graphiques.
- Les montants sont écrits sans séparateur de milliers (`19000`) pour éviter l'écart entre la notation FR et EN. Le symbole € est conservé, sauf avis contraire du LFB.
- Toute enseigne indispensable est traitée en pictogramme. Si du texte s'avère inévitable, il passe dans un calque séparé exporté en deux versions, ce qui complexifie la production : à éviter.

### 4.3 bis Le corrupteur récurrent (décision du 3 décembre 2026)

Le tiers qui propose ou sollicite l'avantage est toujours le même personnage, déguisé. On le reconnaît à des invariants : moustache en guidon, nez pointu, mèche argentée, pin's renard. Ce choix rend le jeu plus lisible, avec un fil rouge à suivre, et ajoute de l'humour.

**Point de vigilance pédagogique :** un « méchant » unique et extérieur pourrait laisser croire que la corruption vient toujours d'un tiers reconnaissable. Plusieurs situations reposent d'abord sur le comportement d'un collaborateur : 05 (conflit d'intérêts), 09 (fractionnement) et 10 (silence). Trois parades :
- en 05 et 09, le corrupteur n'apparaît que comme tiers intéressé (prestataire candidat, vendeur). Le panneau met l'accent sur ce que le collaborateur doit faire : déclarer, respecter les seuils, demander conseil ;
- les leurres continuent de montrer des tiers au cordon orange qui se comportent normalement (échantillon, maintenance) ;
- reconnaître le personnage ne suffit pas, puisqu'il s'agit de comprendre la situation. Le panneau le rappelle.

**Option à valider :** présenter le personnage sur l'écran d'accueil, par exemple « Il est partout, mais jamais sous le même costume », avec la fiche de ses invariants. Cela ferait de la recherche un jeu en deux temps : le repérer, puis comprendre.

### 4.4 Humour et personnage récurrent
- On reprend les 7 gags du §09 et on les répartit, un par grande zone.
- Le personnage récurrent apparaît 5 à 8 fois, toujours à la recherche d'un objet (par exemple son badge), qu'on retrouve à la fin. Pour rester original et éviter tout risque juridique, il **ne doit pas** emprunter les codes de *Où est Charlie ?* : pas de pull rayé rouge et blanc, pas de bonnet à pompon, pas de lunettes rondes réunies sur un même personnage.
- Ce personnage pourra servir de « défi bonus » mentionné dans la synthèse, sans être compté dans les 10 situations.

---

## 5. Architecture technique sans JavaScript

### 5.1 Socle commun
- **Repère unique :** un `<svg viewBox="0 0 W H">`, où W et H sont les dimensions du master en pixels, contient l'`<image>` et les zones. Les deux partagent le même repère, donc l'alignement est garanti à toutes les tailles.
- **Conteneur :** `overflow: auto` avec une `min-width` de l'illustration sur les petits écrans, soit 1 600 à 2 000 px CSS (à tester). Le défilement horizontal est volontaire. On n'ajoute pas `user-scalable=no`, pour garder le zoom natif.
- **Panneaux :** un `<section role="dialog">` en `position: fixed` contient l'extrait HD (`<img>` avec un `alt` détaillé), le titre, l'explication, le réflexe, le lien vers le Code et un bouton de fermeture.
- **Synthèse :** une `<section id="synthese">` avec 10 `<details>/<summary>`. Elle est accessible depuis un lien permanent « Voir la liste des situations ».
- **Mode solutions :** une case à cocher « Afficher les solutions » rend visibles les contours des zones. La règle CSS est du type `#solutions:checked ~ .scene .zone { stroke: … }`.

### 5.2 Deux options à départager lors du spike

| | **Option A : liens et `:target`** (recommandée par le brief) | **Option B : contrôles de formulaire et `:has()`** |
|---|---|---|
| Mécanisme | Chaque zone est un `<a href="#s03">` en SVG. Le panneau `#s03` s'affiche via `:target`. Le bouton de fermeture renvoie vers `#zone-s03`, pour revenir à l'endroit exploré. | Les zones sont des `<label>` HTML positionnées en % au-dessus de l'image, avec des polygones en `clip-path`. Elles pilotent des cases à cocher cachées (`trouve-03`, `ferme-03`). Le panneau s'affiche via `:has(#trouve-03:checked):not(:has(#ferme-03:checked))`. |
| Robustesse | Très élevée. Compatible avec tous les navigateurs. | Bonne sur les navigateurs récents : `:has()` est disponible sur Chrome, Edge, Safari et Firefox depuis fin 2023. Dépend du parc (Q5). |
| Compteur de découvertes | Impossible. `:visited` ne permet de styler que la couleur. | Possible avec un compteur CSS : `counter-increment` sur `:checked`. |
| Repères « déjà trouvée » | Uniquement une couleur dans la liste de synthèse, via `:visited`. | Oui : coche dans la liste, marqueur discret sur l'image. |
| Indices et difficulté | Indices possibles via `details`. Pas de niveau de difficulté. | Possibles : boutons radio `facile` / `expert` qui modulent l'affichage des indices et des zones. |
| Historique | Chaque ouverture crée une entrée d'historique. Le bouton Retour rouvre le panneau précédent, ce qui est plutôt intuitif. | Pas d'entrée d'historique. L'état est perdu au rechargement, ce qui est conforme au brief. |
| Accessibilité | Liens natifs, donc nom accessible et focus simples. | Cases à cocher focalisables. Le focus visible et l'annonce de l'état sont à soigner. |
| Complexité CSS | Faible | Moyenne : environ 10 blocs de règles générées. |

**Recommandation :**
- Partir de l'**option A comme socle**, qui couvre toutes les fonctionnalités obligatoires.
- Ne retenir l'**option B** que si le spike montre qu'elle fonctionne sans défaut sur le parc réel du LFB.
- Le script de génération (§6) permet de basculer de l'une à l'autre sans réécrire les contenus.

### 5.3 Points de vigilance à vérifier pendant le spike
- Défilement parasite à l'activation de `:target`, en particulier la perte de la position horizontale du conteneur. Mitigation : un panneau en `position: fixed` et des ancres de retour placées sur les zones.
- Comportement en `file://` (consultation locale) et dans l'hébergeur retenu.
- Taille du monofichier : images encodées en base64, soit environ +33 %. À mesurer.
- Safari iOS : zoom natif combiné au défilement horizontal dans un conteneur.

### 5.4 Accessibilité
- Chaque zone porte un nom accessible **neutre**, qui ne révèle pas la réponse : « Scène : service des achats, bureau près de la fenêtre ». Le panneau, lui, donne le nom du risque.
- Avec la tabulation, un joueur au clavier passe par toutes les zones cliquables. Si seules les 10 bonnes zones sont cliquables, la tabulation donne directement les solutions. D'où l'intérêt de l'**option « fausses pistes »** (§4.2), qui noie les 10 zones parmi 20 à 30.
- Prévoir une **alternative textuelle** : une description de chaque zone du campus dans la synthèse, pour les utilisateurs de lecteurs d'écran.
- Focus visible marqué, contraste AA, textes redimensionnables, aucune information portée par la seule couleur, `lang="fr"` / `lang="en"`.

---

## 6. Organisation des fichiers et chaîne de production

### 6.1 Arborescence cible

```
integrity-hunt/
├── README.md              Présentation du dossier
├── PLAN.md                Ce document
├── brief/BRIEF.md         Brief de référence
├── docs/
│   ├── decisions.md       Journal des décisions
│   ├── scenes.md          Fiches de scènes (risques, leurres, humour)
│   ├── personnages.md     Bible de personnages
│   └── MAINTENANCE.md     Modifier textes, liens, zones
├── content/
│   ├── fr.json            Tous les textes FR (UI + panneaux)
│   ├── en.json            Tous les textes EN
│   └── zones.json         Cartographie : id, type (risque/leurre), polygone, extrait
├── src/
│   ├── template.html      Gabarit unique
│   └── styles.css
├── art/
│   ├── wireframe.svg      Maquette filaire provisoire (même viewBox)
│   ├── web/               illustration-web.webp (+ fallback JPEG)
│   └── extraits/          s01.webp … s10.webp
├── tools/
│   └── build.py           Génère dist/ (Python standard, sans dépendance)
└── dist/                  Livrable : sortie générée
    ├── fr/index.html
    ├── en/index.html
    ├── assets/            CSS + images
    ├── integrity-hunt-fr.html   (monofichier)
    └── integrity-hunt-en.html   (monofichier)
```

### 6.2 Principe de génération
- Les textes (`content/*.json`) et la cartographie (`zones.json`) sont **séparés** du gabarit. Un seul `build.py` produit les 4 sorties : FR et EN, en multi-fichiers et en monofichier. On évite ainsi la divergence entre les versions.
- La sortie `dist/` est du HTML et du CSS purs, sans aucun JavaScript, conformément au brief. Le script n'est qu'un outil de fabrication.
- `docs/MAINTENANCE.md` explique comment modifier un texte, un lien ou une zone, puis régénérer. Il explique aussi comment éditer directement le HTML de `dist/` en cas d'urgence.

### 6.3 Images

| Fichier | Format | Largeur indicative | Remarque |
|---|---|---|---|
| Master | PNG ou TIFF, et PSD source | 8 000 à 12 000 px | **Hors dépôt Git** (stockage partagé ou Git LFS) |
| Version web | WebP, avec un JPEG de secours si le parc l'exige | Environ 6 000 px | Poids à mesurer. Compromis entre lisibilité au zoom et temps de chargement. |
| Version mobile (option) | WebP | Environ 3 500 px | Via `<picture>` / `srcset`, si le SVG l'autorise ; sinon une seule version. À tester. |
| Extraits HD × 10 | WebP | Environ 1 200 px | Affichés dans les panneaux |

---

## 7. Qualité de l'illustration

### 7.1 Grille de contrôle, avant chaque validation
- [ ] Le nombre de personnages est compris entre 120 et 180. Aucun visage, aucune posture ni aucune tenue n'est dupliqué.
- [ ] Mains, anatomie et objets sont cohérents : pas de fusion d'objets.
- [ ] La perspective plongeante est cohérente d'une zone à l'autre, et les raccords sont invisibles.
- [ ] L'image ne contient aucun texte, ni pseudo-texte illisible.
- [ ] Aucune scène à risque n'est entourée ou signalée, et aucune ne se distingue par sa couleur ou son éclairage.
- [ ] Chaque scène à risque reste compréhensible une fois trouvée : l'indice est lisible au zoom.
- [ ] Le rendu évoque un album illustré, pas une infographie corporate, du vectoriel « SaaS » ou de la 3D isométrique.
- [ ] La diversité des métiers, des âges et des populations est représentée.
- [ ] L'œuvre est originale, sans emprunt reconnaissable à une franchise existante.

### 7.2 Test de difficulté (au stade du crayonné, puis sur l'image finale)
- Faire jouer **5 à 8 collaborateurs** qui ne connaissent pas le projet.
- Mesurer, pour chaque situation : trouvée ou non, temps nécessaire, compréhension du message.
- Corriger si une scène est trouvée par tous en moins d'une minute (trop évidente) ou par personne (introuvable, ou indice illisible).
- Les seuils sont à fixer ensemble. Ce test est le meilleur garant du critère « ni caricaturales ni immédiatement évidentes ».

---

## 8. Recette

| Domaine | Vérifications |
|---|---|
| Fonctionnel | 10 zones et leurres ; ouverture et fermeture des panneaux ; retour à la zone ; liste ; mode solutions ; liens internes ; options retenues |
| Sans JavaScript | JavaScript désactivé dans le navigateur ; aucune balise `<script>` ; aucun appel réseau externe (onglet Réseau vide hors ressources locales) |
| Navigateurs | Chrome, Edge, Firefox et Safari, dernières versions et parc LFB ; iOS Safari ; Android Chrome |
| Appareils | Ordinateur (1 366 px à 2 560 px de large), tablette (portrait et paysage), smartphone |
| Alignement | Zones alignées sur l'image à 50 %, 100 % et 200 % de zoom, et à chaque taille d'écran |
| Accessibilité | Parcours complet au clavier ; NVDA et VoiceOver ; contraste ; zoom à 200 % du texte |
| Modes de diffusion | Serveur statique ; hébergeur LFB retenu ; `file://` ; monofichier hors ligne |
| Contenu | Relecture Compliance et Juridique des versions FR et EN ; vérification de tous les liens ; relecture orthographique |
| Performance | Poids total ; temps d'affichage de l'image sur le réseau interne et en 4G |

---

## 9. Planning indicatif

Les estimations ci-dessous sont des **hypothèses** : elles dépendent de l'illustrateur, du nombre d'allers-retours de validation et des disponibilités de la Compliance.

| Semaine | Contenu (lots 0–1) | Illustration (lots 2–3) | Développement (lots 4–5) |
|---|---|---|---|
| S1 | Cadrage Q1 à Q7 ; adaptation des situations au Code | Consultation et choix de l'illustrateur | — |
| S2 | Rédaction des panneaux FR | Moodboard, plan de masse | Spike A/B sur maquette filaire |
| S3 | Validation Compliance ; traduction EN | Fiches de scènes, bible de personnages | Gabarit, CSS, script de génération |
| S4 | Validation Juridique | Crayonné global, puis validation | Panneaux, synthèse, solutions, accessibilité |
| S5–S6 | Textes leurres et alternatives | Crayonnés détaillés, validation Compliance des scènes | Options, recette technique sur maquette |
| S6–S9 | — | Encrage, couleur, raccords | — |
| S7 | — | **Test de difficulté** sur crayonné | — |
| S10 | — | Exports (master, web, extraits) | Intégration et cartographie des zones |
| S11 | Recette contenu | — | Recette complète, corrections |
| S12 | **Mise en ligne** | | |

Le **chemin critique** est l'illustration.

**Si la date du 9 décembre 2026 est maintenue :** l'expérience complète n'est pas réalisable dans ce délai. Il reste deux options réalistes, à arbitrer (Q1) :
1. **Annonce le 9 décembre**, avec un teaser (accroche, visuel de couverture ou crayonné) et un lancement complet plus tard dans l'année.
2. **Viser le 9 décembre 2027**, avec un calendrier confortable et la possibilité de tester sérieusement la difficulté.

---

## 10. Risques projet

| Risque | Impact | Parade |
|---|---|---|
| L'illustration n'atteint pas la qualité d'un album, ou ressemble à de l'IA. | Critère de succès n°2 non atteint | Choisir un illustrateur sur portfolio, valider à chaque étape, appliquer la grille §7.1 |
| Les scènes sont trop évidentes ou introuvables. | Pédagogie et plaisir de jeu | Test utilisateurs au stade du crayonné (§7.2) |
| Les messages sont inexacts au regard du Code. | Risque de conformité | Validation Compliance et Juridique, sans aucun renvoi inventé |
| `:has()` n'est pas supporté par le parc. | Options non fonctionnelles | Socle en option A ; options en amélioration progressive |
| L'hébergeur intranet modifie le HTML ou ajoute des traceurs. | Contraintes du brief non respectées | Tester tôt sur l'hébergeur cible (Q5) ; prévoir le monofichier en secours |
| L'image est trop lourde sur mobile. | Expérience dégradée | Version mobile allégée ; mesures en recette |
| Ressemblance avec *Où est Charlie ?* | Risque juridique | Charte du personnage récurrent (§4.4) ; revue juridique |
| Divergence entre FR et EN | Incohérences | Génération depuis des fichiers de contenu uniques (§6.2) |

---

## 11. Journal des décisions

Ce journal sera tenu dans `docs/decisions.md`.

| Date | Décision | Par |
|---|---|---|
| 2026-12-03 | Création du dossier projet `integrity-hunt/`, indépendant des autres fichiers du dépôt | — |
| 2026-12-03 | Illustration produite par blocs assemblables (kit commun, script `art/assemble.py`) | Demande du porteur |
| 2026-12-03 | **Un personnage corrupteur récurrent**, reconnaissable à des invariants et déguisé selon la scène, est présent dans les 10 situations (voir `art/README.md`) | Demande du porteur |
| 2026-12-04 | Six langues : français, anglais, allemand, espagnol, espagnol du Mexique (écarts de vocabulaire seulement, sur la base de l'espagnol), néerlandais de Belgique. Tutoiement en espagnol, vouvoiement ailleurs | Demande du porteur ; pertinence de l'espagnol du Mexique et du flamand pour les effectifs : à confirmer |
| 2026-12-04 | Jeu sans JavaScript : état porté par des cases à cocher lues en CSS (`:has()`), écrans par ancres (`:target`), compteur en compteurs CSS, loupe en CSS (grille de cases au survol, souris uniquement) | Contrainte du brief |
| 2026-12-04 | Les extraits des fiches sont des recadrages CSS de l'illustration (pas d'images supplémentaires) | Poids du monofichier |
| 2026-12-04 | Interface aux couleurs corporate LFB 2026 (nuancier « Couleurs corpo 2026 ») et police Roboto, embarquée dans le jeu (licence SIL OFL 1.1), Arial à défaut | Demande du porteur |
| 2026-12-04 | Navigation sans liens internes (`#…`), remplacés par des cases à cocher, des boutons radio et des fenêtres `popover` : dans SharePoint, ces liens ouvraient un nouvel onglet | Test du porteur sur SharePoint |
| 2026-12-04 | Titre « Où se cache le risque de corruption ? » ; règles réécrites (4 points) ; retrait des mentions « sans JavaScript », « version de travail », de l'avertissement sur le suspect, du bloc Code de conduite et du contact Compliance ; fiche réordonnée (la scène d'abord, numérotée 1-2-3) ; fenêtres réduites et limitées à la hauteur de l'écran | Retours du porteur |
| 2026-12-04 | Plus de personnages aux deux bras levés : gestes `reach` et `cheer` à un seul bras, `shrug` mains ouvertes à la taille ; personnage récurrent du vestiaire (bloc 04) vu de dos, une main dans une blouse | Retour du porteur : on aurait dit des gens braqués |
| 2026-12-04 | Un fichier HTML autonome par langue (`dist/integrity-hunt-<langue>.html`), sans choix de langue dans le jeu ; abandon de la version en plusieurs fichiers et de la page de choix de langue | Demande du porteur |
| 2026-12-04 | Textes des situations revus par le porteur (s02, s03, s05, s07, s08, s09), reportés dans les 6 langues ; seuil de la situation 09 porté à 20000 € (demandes à 19000 €), dans les textes et dans l'illustration ; « direction commerciale internationale » devient « direction internationale » | Relecture du porteur |
| 2026-12-04 | Situation 07 redessinée selon le nouveau texte du porteur : un collaborateur tient le chèque géant ; le corrupteur, responsable de l'association, lui montre sur sa tablette sa prise de parole en faveur du laboratoire (le bon de commande disparaît) | Relecture du porteur |
| 2026-12-06 | Deuxième relecture des textes des situations (document Word annoté) : « Pourquoi » et « Le bon réflexe » précisés pour la plupart des situations ; noms de services sans « service » ni « direction » (Achats, Ressources Humaines, Comptabilité, Opérations Internationales) ; reportée dans les 6 langues | Relecture Compliance |
| 2026-12-06 | Situation 04 : commentaires de relecture appliqués (« sans aucun lien avec le programme » retiré de la scène ; « Pourquoi » : cadeaux interdits par principe, seuls certains avantages strictement encadrés permis) | Relecture Compliance, validée par le porteur |
| 2026-12-07 | Accueil en 5 étapes : nouvelle étape « Pour explorer la scène » (loupe et zoom, illustrés par des recadrages du laboratoire, sans zone cliquable), reprise dans la fenêtre « Règles » ; nom du jeu suivi d'un astérisque en français, renvoyant à « La chasse à l'intégrité » (traduction proposée, obligation légale) ; texte « Pourquoi » de la situation 06 revu | Demande du porteur |
| 2026-12-09 | Version tchèque (`content/cs.json`, `dist/integrity-hunt-cs.html`), traduite à partir des textes français en vigueur, à faire relire par un locuteur natif ; police Roboto « latin étendu » embarquée seulement dans les pages qui en ont besoin, les six autres fichiers restent inchangés | Demande du porteur |

---

## 12. Ce que je peux produire dans ce dépôt, en attendant les réponses

1. La maquette filaire SVG du campus (`art/wireframe.svg`), qui sert de plan de composition pour l'illustrateur et de support provisoire au développement.
2. Le spike technique des options A et B, puis la page complète sans JavaScript sur la maquette.
3. Le script `build.py` (FR, EN et monofichiers) et `MAINTENANCE.md`.
4. Les projets de textes FR et EN des panneaux, rédigés à partir du brief, avec des **emplacements vides** pour les références du Code en attendant la Compliance.
5. Les fiches de scènes et la bible de personnages, à remettre à l'illustrateur.
