# Illustration — production par blocs

L'illustration est construite **bloc par bloc**, chaque bloc étant une zone du campus. Les blocs partagent le même kit graphique, puis on les assemble en un master unique.

> **Statut : exploration.** Ces blocs servent de maquette avancée : ils fixent la composition, la place des scènes, la densité et le ton. Ils permettent aussi de développer la page dès maintenant. La question de la production finale reste ouverte : réalisation par un illustrateur à partir de ce plan, ou poursuite de cette approche (voir `../PLAN.md`, Q2).

## Arborescence

| Chemin | Rôle |
|---|---|
| `kit/kit.py` | Kit commun : palette, projection, personnages paramétrables (`Person`, `rand_person`), objets, filtre « encre » et grain papier |
| `kit/toon.py` | Nouveau générateur « dessiné à la main » : têtes, traits d'épaisseur variable (`brush`), raccords exacts entre traits (`meet`), corrupteur et acheteuse de la situation 01 |
| `kit/toonperson.py` | `ToonPerson` : personnage de scène du nouveau générateur, même interface que `kit.Person` (utilisé par le bloc 01) |
| `kit/inspect.js` | Rendus séparés trait / remplissage et géométrie des traits, pour les tests de jonction |
| `kit/campus.py` | Éléments partagés : constantes du master, classe `Block`, mobilier, structure des bâtiments, sol extérieur des lignes 2 et 3, objets de raccord |
| `kit/props2.py` | Accessoires des lignes 2 et 3 : photo de vacances, ciseaux, demandes d'achat, chèque géant, bon de commande, trophée, colis, billets, enveloppe, tampon « douane », chariot élévateur, rayonnages, camion, vélo, kiosque, canard… |
| `assemble.py` | Assemblage des blocs en `master.svg` + `master.zones.json` + `previews/master.jpg` |
| `kit/render.js` | Rendu PNG d'un SVG avec Playwright : `node kit/render.js in.svg out.png [échelle] [x y l h]` |
| `blocks/blocNN_*.py` | Composition d'un bloc. Produit `blocNN.svg` (aperçu), `blocNN.frag.svg` (pour l'assemblage) et `blocNN.zones.json` |
| `characters/` | Fiche du corrupteur, planche des expressions et des gestes |
| `previews/` | Aperçus JPEG des blocs et des planches |

Régénérer un bloc, puis tout assembler :

```
python3 blocks/bloc02_admin_est.py && node kit/render.js blocks/bloc02.svg previews/bloc02.jpg
python3 assemble.py          # régénère tous les blocs, assemble, produit previews/master.jpg
```

## Tests

```
python3 -m pytest tests -q                      # environ 2 min, demande node + Playwright (déjà présents)
UPDATE_BASELINES=1 python3 -m pytest tests -q   # après un changement visuel voulu : régénère les images de référence
```

| Fichier | Ce qui est vérifié |
|---|---|
| `tests/test_toon.py` | Pour chaque personnage du registre `CHARACTERS` et chaque expression : yeux dans la tête ; pupilles dans les yeux et sous la paupière ; verres de lunettes séparés, chaque œil dans son verre, pont qui relie les deux verres ; nez devant le verre du fond et derrière le verre proche ; mains et accessoires attachés (poignet, cadeau, boucle d'oreille) ; SVG valide, sans NaN ni filtre de tremblé ; ids uniques et références résolues quand plusieurs personnages partagent un document ; rendu d'un seul tenant (aucun morceau qui flotte) ; aucun changement visuel par rapport aux images de `tests/baselines/`. |
| `tests/test_toonperson.py` | Personnages de scène du nouveau générateur, dans toutes les poses (`ARMS`), assis, de dos, en marche, en fauteuil, en sieste, avec chaque coiffure, chapeau et tenue : SVG valide et net (aucun filtre) ; rendu d'un seul tenant ; **jonctions** (contours fermés, aucun trait qui dépasse) ; **perspective** (pied du fond plus haut, ombre au sol projetée avec la pente des lignes de fuite de la pièce) ; **lumière** (ombre propre du buste à droite de l'écran, quel que soit le sens du personnage) ; **nez et lunettes** (de trois quarts, le nez passe devant le verre du fond et en cache la partie qu'il recouvre ; il ne cache rien du verre proche), sur 13 variantes (nez pointu, expressions, miroir, tête penchée, assis, moustache, foulard, chapeau, barbe). `head_at()` : un point de la tête tombe bien sur la tête dessinée, quelle que soit la pose. Blocs (les 12) : au moins 40 personnages du nouveau générateur pour la ligne 1, au moins 15 pour les lignes 2 et 3 ; aucun trait tremblé (ni décor ni personnages). |
| `tests/lines.py` | Outil d'analyse des traits utilisé par les tests de jonction : contours ouverts, traits qui dépassent, raccords manqués de peu, bouts qui dépassent après un croisement. |
| `tests/test_pipeline.py` | Assemblage du master sans erreur ; master et fragments de blocs valides ; zones cliquables dans le master et dans leur bloc ; situations à risque sans chevauchement ; corrupteur présent ; toutes les poses du générateur `kit.py` se calculent. |

Les tests ont été vérifiés en réintroduisant volontairement six défauts : les verres qui se chevauchent (bug signalé), une boucle d'oreille décrochée, une pupille cachée par la paupière, une main détachée du bras, une couleur modifiée et un filtre de tremblé ajouté. Chacun fait échouer au moins un test. Ils ont aussi révélé un défaut réel, corrigé depuis : l'apiculteur du bloc 02 et sa zone cliquable débordaient du haut de l'image.

Un nouveau personnage dessiné s'ajoute à `CHARACTERS` dans `kit/toon.py` : il est alors couvert automatiquement. Pour qu'un raccord soit contrôlé, le dessin doit le déclarer avec `cv.note("attach", (libellé, point_a, point_b, tolérance))`.

## Personnages : squelette articulé

Chaque personnage est calculé à partir d'un squelette : bassin, buste, épaules, coudes, mains, genoux, chevilles. Les membres sont dessinés comme des courbes effilées.

- **Silhouettes :**
  - 8 morphologies (`BODY` : average, slim, lanky, broad, round, stocky, pear, petite), qui font varier carrure, taille, hanches, ventre, longueur du buste et des jambes, et épaisseur des membres ;
  - 5 formes de tête (`HEADS`) ;
  - 7 tenues (`outfit` : chemise rentrée avec ceinture, pull, t-shirt, blouse de labo, robe, manteau long, gilet ouvert).
- **Poses :**
  - la consigne d'une pose est la cible de la main (presets `ARMS` ou coordonnées). Le coude est placé par cinématique inverse, avec des longueurs de bras constantes ;
  - chacun a un déhanché propre (jambe d'appui, buste incliné, tête légèrement penchée) ;
  - `lean` penche le buste à partir des hanches, `walk` fait marcher avec balancement des bras ;
  - assis vu de face ou de dos, fauteuil roulant.
- **Visages :**
  - 18 expressions (`expr`) : neutral, smile, grin, laugh, talk, o, surprised, shocked, worried, nervous (goutte de sueur), sad, angry, sly, thinking, wink, tired, yawn, sleep. Chacune règle sourcils, paupières et bouche ;
  - traits tirés au sort par personnage : forme du nez (rond, bouton, long, busqué, large), style d'yeux (point, ovale, paupière lourde, cils), largeur des sourcils et de la bouche, taches de rousseur, rides avec l'âge ;
  - barbe en 4 styles (pleine, bouc, mal rasée, courte), jamais avec un voile ; lunettes rondes ou rectangulaires.
- **Mains :** 10 formes (`relaxed`, `fist`, `open`, `point`, `shush`, `thumbsup`, `hold`, `pen`, `palmup`, `shake`), dessinées dans l'axe de l'avant-bras. Chaque preset de bras choisit les siennes (`HAND_MAP`), et le paramètre `hands=("open", "point")` permet de les imposer. Nouveaux presets de bras : `thumbsup`, `explain`, `explain2`, `handshake`, `facepalm`, `pocket`.
- **Rendu inspiré du pen « CSS Cartoon » d'Alvaro Montoro** (licence MIT) : procédés transposés en SVG, aucun code repris.
  - tête faite de deux masses (crâne, mâchoire inclinée) sous un contour d'encre commun, sans trait à la jonction ;
  - plans d'ombre à bord net : dessous du visage, arrière du crâne, ombre du menton sur le cou, côté ombré des vêtements et des membres (`url(#vol)`) ;
  - grands yeux qui se touchent, paupière supérieure en aplat de peau dont l'inclinaison porte l'expression ; sourcils en aplats effilés ; nez par-dessus les yeux, avec dégradé ; oreille posée sur les cheveux ; reflet sur les cheveux ;
  - trait plus épais côté ombre : filtre `weight`, copie d'encre décalée sous chaque personnage ;
  - têtes agrandies de 15 % (`HEAD_K`) pour que les visages se lisent à l'échelle de la scène.
  - Comparaison : `previews/avant_apres_style.jpg`.
- **Planche de référence :** `characters/planche_visages_mains.py` produit `previews/planche_visages_mains.jpg`.
- **Variété automatique :** `rand_person(seed)` tire au sort morphologie, tête, tenue, coiffure, couleurs, âge, lunettes et barbe. La graine rend le résultat reproductible.

## Personnages dessinés à la main (`kit/toon.py`) — en test

Deuxième méthode, construite sur le modèle du pen « CSS Cartoon » d'Alvaro Montoro (licence MIT ; construction de la tête transposée en SVG). Elle est testée sur deux personnages, le corrupteur et l'acheteuse de la situation 01 : `characters/duo.py` → `previews/duo.jpg`, et comparaison `previews/comparaison_methodes.jpg`.

- **Composition écrite à la main** pour chaque personnage, au lieu d'un assemblage de formules qui combine des pièces au hasard.
- **Contours ouverts :** un trait seulement là où le dessin en a besoin. Le visage, par exemple, n'a de trait qu'à droite et en bas.
- **Traits d'épaisseur variable** (`brush`), plus épais en bas et côté ombre.
- **Ombres en aplats nets**, découpées par la forme qui les porte.
- **Raccords soignés :** épaule arrondie qui prolonge l'emmanchure, coude fermé par une rotule, bras du fond masqué plutôt qu'à moitié visible.
- **Aucun filtre de tremblé :** le dessin reste net.

### Dans les scènes : `ToonPerson` (`kit/toonperson.py`)

Les blocs 01 à 04 dessinent tous leurs personnages avec le nouveau générateur. Il suffit de deux lignes en tête de bloc : `from toonperson import use_toon` puis `Person = use_toon()`.

- **Même interface que `kit.Person`** : mêmes paramètres, mêmes poses (`ARMS`), même squelette ; seul le dessin change.
- **Tête du nouveau générateur**, ramenée à l'échelle du corps. La tête et le cou tournent ensemble autour de la base du cou, ce qui garde l'oreille et le cou raccordés quand le personnage penche la tête.
- **Membres d'un seul tenant**, arrondis au coude et au genou. Le contour d'un bras posé sur le buste s'arrête au buste, sans anneau de traits à l'emmanchure.
- **Perspective** (projection oblique de la pièce) :
  - le pied du fond est un peu plus haut et un peu plus à droite ;
  - les membres du fond sont plus sombres et dessinés derrière ;
  - l'ombre au sol est un disque du sol projeté.
- **Lumière unique en haut à gauche** de la scène : l'ombre propre est toujours à droite de l'écran.
- **Tout est net (décision du 4 décembre 2026) :** ni le décor ni les personnages n'ont plus de trait tremblé. Comparaison qui a servi au choix : `previews/comparaison_decor_rdc.jpg` et `previews/comparaison_decor_etage.jpg`. L'ancien tremblé du décor reste disponible : `INK_DECOR=1 python3 assemble.py`.
- **Accessoires du nouveau générateur :** `stetho=True` (stéthoscope, signe des professionnels de santé), `glasses_up=True` (lunettes remontées sur la tête).
- **Accessoires sur la tête :** `p.head_at(x, y)` donne, après `render`, la position à l'écran d'un point de la boîte 100 de la tête (yeux vers y = 50, front vers y = 30). Les accessoires suivent ainsi la tête, même penchée ou en miroir (exemple : le masque de nuit du voyageur, bloc 02).
- **Lunettes :** le verre du fond est masqué par le nez (`Canvas.hide`), qui avance devant lui en vue de trois quarts.
- **Limite :** à l'échelle de la scène, les mains restent simplifiées (poing, main ouverte, doigt tendu). Elles n'ont pas le détail des deux personnages de `kit/toon.py`.

## Conventions communes (indispensables à la fusion)

- **Repère global :** chaque bloc dessine directement dans le repère du master, à l'emprise (colonne × 2 600, ligne × 1 540). Les pièces du bâtiment administratif ont toutes leur origine X à `OX = 215`, ce qui fait se raccorder parquets, plinthes et dalles.
- **Taille d'un bloc :** 2 600 × 1 540 unités. Le master est une grille de blocs. Le §6.3 du plan vise un master d'environ 10 400 px de large.
- **Projection oblique « maison de poupée » :** 1 unité de profondeur décale le point de +0,25 en x et de −0,6 en y. Il n'y a pas de point de fuite, ce qui permet de poser les blocs côte à côte sans rupture de perspective.
- **Bâtiments en coupe :** un étage mesure 576 unités (dalle de 36, mur du fond de 300, sol de 240). Les dalles d'un bloc voisin doivent tomber sur les mêmes ordonnées globales (bloc 01 : 330, 906, 1 482).
- **Personnages :** 150 unités de haut à l'échelle 1. L'échelle courante dans les pièces est `S = 1.2`. Tous les personnages sont dessinés tournés vers la droite, puis passés en miroir si besoin.
- **Badges :** cordon bleu pour les collaborateurs, cordon orange pour les visiteurs, prestataires et fournisseurs. Cet indice discret sert le jeu.
- **Aucun texte dans l'image :** on n'utilise que des pictogrammes et des logos fictifs (cercle, triangle, carré).
- **Cartographie :** chaque bloc exporte `blocNN.zones.json`, avec l'emprise `[x, y, l, h]` de chaque scène dans le repère du bloc. Il faut y ajouter l'origine du bloc dans le master pour obtenir les zones cliquables.

## Grille d'assemblage proposée (à valider)

| | Colonne 1 | Colonne 2 | Colonne 3 | Colonne 4 |
|---|---|---|---|---|
| **Ligne 1** | **B01** Admin ouest : toit, Achats [01], Finance [06] ✅ | **B02** Admin est : Dir. commerciale int. [08], RH [02] ✅ | **B03** Centre de congrès : amphithéâtre, hall d'exposition [04] ✅ | **B04** Laboratoire R&D : serre, biologie, analyse (sans situation) ✅ |
| **Ligne 2** | **B05** Admin ouest bas : salle de réunion [05], bureaux admin [09] ✅ | **B06** Admin est bas : sélection des fournisseurs, hall d'accueil des partenaires [07], parvis ✅ | **B07** Restaurant, self-service, terrasse ✅ | **B08** Salle propre, production, aire de livraison ✅ |
| **Ligne 3** | **B09** Allées, abri vélos, kiosque [10] ✅ | **B10** Jardins et fontaine ✅ | **B11** Quai logistique [03] ✅ | **B12** Entrepôt ✅ |

**Fusion (`assemble.py`) :** chaque bloc est découpé à son emprise, sans tremblé (décor net). Le grain papier est appliqué une seule fois sur l'ensemble. Trois règles de raccord :
1. **Cloison à la couture :** à l'intérieur d'un bâtiment, une cloison coupée tombe pile sur la limite des blocs (bloc 01 | bloc 02 : `ADMIN_SPLIT_X`). Le bloc de droite dessine sa section et sa face. Le bloc de gauche ne place rien dans les 40 unités qui la précèdent.
2. **Objets de raccord :** un objet à cheval sur deux blocs (édicule du toit, arbre…) est défini une seule fois dans `campus.py` et appelé par les deux blocs. Le découpage reconstitue l'objet entier.
3. **Structures continues** (toit, dalles, ciel) : chaque bloc les dessine avec les mêmes fonctions et les mêmes paramètres, un peu au-delà de son emprise.

## Bloc 01 — contenu

- **55 personnages.**
- **Situations à risque :** 01 (cadeau du fournisseur), 06 (prestation fictive : rapport aux pages blanches, carton « livrables » vide, tampon de validation levé).
- **Leurres :** anniversaire avec cadeau, remise d'un échantillon technique avec bordereau, manager qui félicite un collaborateur par une poignée de main, documents contrôlés et validés, prestataire qui répare réellement l'éclairage.
- **Humour :** feuille emportée par le vent, trop de cafés, bourrage d'imprimante, pile de dossiers, chat endormi, sieste, personnage récurrent (béret, écharpe orange) qui cherche son badge.

## Bloc 02 — contenu

- **43 personnages** (98 sur le master à deux blocs).
- **Situations à risque :**
  - **08, l'intermédiaire douteux :** un visiteur au cordon orange, penché vers la directrice, lui montre sur une tablette une photo où il serre la main d'un officiel devant un bâtiment à colonnes. Sur la table, un document marqué d'un grand « % ».
  - **02, le recrutement de complaisance :** un partenaire tend un CV dont la photo lui ressemble, en brandissant un contrat de partenariat (anneaux entrelacés). Indice supplémentaire : parmi les candidats qui attendent, un jeune homme porte les mêmes cheveux blonds et les mêmes lunettes rouges.
- **Leurres :** visioconférence avec un partenaire étranger, candidats en attente d'entretien, accueil d'un nouvel arrivant avec son kit.
- **Humour :** apiculteur et ruches sur le toit, voyageur en décalage horaire avec une valise couverte d'autocollants, avion en papier, plante trop arrosée. Le personnage récurrent fouille une corbeille.

## Bloc 03 — contenu

- **40 personnages.**
- **Situation à risque 04, l'invitation inappropriée :** en marge d'un stand, derrière sa cloison latérale, le corrupteur déguisé en délégué (nœud papillon, lunettes, cordon orange) glisse à un professionnel de santé deux billets sans lien avec le congrès : l'un porte un pictogramme de stade, l'autre un pictogramme d'opéra.
- **Convention du congrès :** les professionnels de santé portent un stéthoscope et un cordon de badge vert.
- **Leurres :**
  - dans l'amphithéâtre, un professionnel de santé présente ses travaux au pupitre ;
  - sur un autre stand, un délégué remet une documentation scientifique à un professionnel de santé. C'est le même geste que la situation 04, dans un contexte normal.
- **Humour :** un chercheur cherche ses lunettes, posées sur sa tête (session de posters) ; un retardataire entre dans l'amphithéâtre sur la pointe des pieds, café à la main ; un laveur de vitres salue depuis sa nacelle.
- **Personnage récurrent :** il fouille les badges de l'accueil, à la recherche du sien.
- **Raccords avec le bloc 02 :** l'arbre entre les deux bâtiments et une passerelle vitrée au niveau de l'étage haut. Elle est définie une seule fois (`footbridge()` dans `campus.py`) et un congressiste la traverse.

## Bloc 04 — contenu

- **40 personnages.** C'est le bord droit du master.
- **Aucune situation à risque :** c'est une zone riche et « innocente », pour l'entrée du regard (plan, §4.1).
- **Leurres :**
  - déjeuner entre collègues dans le coin repas du laboratoire de biologie ;
  - un auditeur qualité contrôle et valide les cahiers de laboratoire (classeurs, tampon, document coché).
- **Humour :**
  - un chercheur sort de la chambre froide, bonnet givré ;
  - une file d'attente s'allonge devant le micro-ondes ;
  - une plante de la serre a tant poussé qu'elle perce le toit.
- **Personnage récurrent :** il fouille les poches des blouses du vestiaire.
- **Décor :**
  - sorbonnes, paillasse avec verrerie et étagère à réactifs, douche de sécurité et lave-œil en pictogrammes ;
  - chaîne d'analyse, robot de pipetage dans sa vitrine ;
  - serre de recherche et cheminées sur le toit.
- **Raccord :** le tronc de l'arbre placé entre le congrès et le laboratoire descend dans le bloc 08, qui le redessine.

## Lignes 2 et 3 : géométrie commune

- **Bas des bâtiments (ligne 2) :** deux étages de plus, planchers à `N0_Y = 2058` et `G_Y = 2634`. Le rez-de-chaussée est au niveau du sol extérieur. `lower_slabs()`, `lower_gable(x)` et `lower_facade(gb)` prolongent les dalles, les pignons et les façades est de la ligne 1.
- **Sol extérieur :** `EXT = Room(0, G_Y, 0)`. Les X du sol sont les x écran à Z = 0 ; Z < 0 vient vers le spectateur. `zy(Z)` donne l'ordonnée écran d'une profondeur. Bandes : trottoir (Z 0 à −90), allée principale (Z −760 à −900, soit y 3090 à 3174), route de service (Z −2700 à −3000) et sa clôture.
- **Fonctions pures du repère global :** `landscape(x0, x1)` (ciel, collines, rideau d'arbres entre les bâtiments), `exterior(x0, x1, y0, y1)` (herbe, trottoir, allée, route), `road_trees()` (alignement le long de la route). Deux blocs voisins dessinent la même chose de part et d'autre de la couture.
- **Objets de raccord ajoutés :**
  - `promenade_life()` : les réverbères et les passants de l'allée principale ont les pieds dans la ligne 3 et la tête dans la ligne 2. Les blocs des deux lignes les dessinent ;
  - `parvis()` : le parvis du hall d'accueil (bloc 06) se termine dans le bloc 10 ;
  - troncs des arbres de raccord de la ligne 1 (blocs 07 et 08), cloison de la couture 05 | 06 (dessinée par le bloc 06).
- **Règle observée :** rien de vivant ne chevauche une couture, sauf les objets de raccord ci-dessus.
- **Densité :** les blocs des lignes 2 et 3 sont plus aérés (15 à 38 personnages). Le master compte **environ 350 personnages** (somme des blocs : 369, dont une dizaine de passants de l'allée comptés deux fois). C'est nettement plus que les 120 à 180 du brief : **décision à prendre**.

## Bloc 05 — contenu

- **Situation 05, le conflit d'intérêts (salle de réunion, N0) :** le corrupteur, prestataire candidat, présente son offre au jury. Une membre du jury lui fait un clin d'œil et un signe de la main ; devant elle, sur son dossier, une photo de vacances (plage, palmier) où elle pose à côté de lui.
- **Situation 09, le contournement des contrôles (bureaux, RDC) :** sur le bureau, trois demandes d'achat identiques à « 19000 € » ; au mur, la note de procédure « ≥ 20000 € » avec deux paraphes. Le corrupteur, vendeur, découpe aux ciseaux une commande en trois parts de « 19000 », dont les chutes jonchent le sol. L'acheteur, nerveux, signe.
- **Leurres :** des collègues se montrent leurs photos de vacances sur une tablette (jumelle de 05) ; trois copies d'un même document pour une réunion (jumelle de 09).
- **Humour :** un chat s'installe devant la caméra pendant une visio ; un collègue arrose une plante… peinte sur une affiche.
- **Raccord :** fin du tronc de l'arbre du bloc 01 jusqu'au sol.

## Bloc 06 — contenu

- **Situation 07, le don intéressé (hall d'accueil) :** un collaborateur tient un chèque géant de soutien de « 20000 € » ; le corrupteur, responsable de l'association (bonnet, écharpe), lui montre sur sa tablette la prise de parole qu'il vient de faire en faveur du laboratoire (pupitre, bulle avec un cœur et une fiole). Une enveloppe épaisse traîne à leurs pieds.
- **Leurres :** une réunion normale de sélection des fournisseurs (jumelle de 05, sans photo ni connivence) ; un manager remet un trophée à une collaboratrice applaudie par ses collègues (jumelle de 07).
- **Humour :** un livreur disparaît derrière une pile de colis plus haute que lui ; un écran entièrement couvert de notes repositionnables.
- **Décor :** accueil, salon d'attente, mur du logo, parvis avec mâts et drapeaux sans texte.

## Bloc 07 — contenu

- **Aucune situation à risque :** zone « innocente » au centre de l'image.
- **Leurre :** un déjeuner de travail modeste (sandwichs, eau, documents).
- **Humour :** cinq desserts sur un seul plateau ; en terrasse, un pigeon chipe une frite à une congressiste.
- **Personnage récurrent :** il cherche son badge sous une table du restaurant.
- **Décor :** restaurant avec ardoise du menu en pictogrammes et prix en chiffres, self-service avec cuisiniers en toque, cuisine, plonge, terrasse sous parasols.

## Bloc 08 — contenu

- **Aucune situation à risque.**
- **Leurre :** un technicien externe (cordon orange) intervient sur la machine de conditionnement avec l'opérateur.
- **Humour :** une boîte à pizza au milieu des boîtes de médicaments sur le convoyeur.
- **Décor :** salle propre (tenues blanches, capuches, masques), ligne de conditionnement, contrôle qualité, cuves de fabrication, chariot élévateur, distributeur, camion sur l'aire de livraison.

## Bloc 09 — contenu

- **Situation 10, le silence :** derrière une haie, le corrupteur incognito (imperméable, chapeau) remet une enveloppe épaisse à un collaborateur. Une témoin les voit ; son collègue lui fait « chut », le doigt sur la bouche.
- **Leurre :** des collègues discutent, café à la main, au kiosque (jumelle de 10).
- **Humour :** un cycliste ne retrouve que sa roue avant, toujours cadenassée à l'arceau.
- **Décor :** abri vélos, allée secondaire, pique-nique, banc, route avec voiture.

## Bloc 10 — contenu

- **Aucune situation à risque.**
- **Personnage récurrent :** il retrouve enfin son badge, dans le bec d'un canard de la fontaine. C'est la fin de son fil rouge (6 apparitions sur le master).
- **Leurre :** un pot de départ en plein air, avec un cadeau collectif pour une collègue qui part à la retraite.
- **Humour :** un jardinier taille une haie en forme de molécule.

## Bloc 11 — contenu

- **Situation 03, le paiement de facilitation :** sur une table, un colis bloqué (ruban rouge et blanc, pictogramme « douane »). Le corrupteur, transitaire (gilet, casquette), tend la main en tenant un tampon ; un collaborateur sort à moitié une liasse de billets d'une enveloppe.
- **Leurre :** au poste de garde, un chauffeur fait contrôler et tamponner ses documents de transport (jumelle de 03).
- **Humour :** un carton dont les flèches « haut » pointent vers le bas.
- **Décor :** quai de chargement avec portes sectionnelles, camion à quai, conteneurs, palettes.

## Bloc 12 — contenu

- **Aucune situation à risque.** C'est le coin inférieur droit du master.
- **Leurre :** un livreur remet un colis contre signature.
- **Humour :** un chariot élévateur transporte un minuscule colis sur une énorme palette.
- **Décor :** entrepôt en coupe (sans toit ni façade avant), rayonnages à palettes, préparateurs, pile de palettes vides.

## Le corrupteur, personnage récurrent des situations à risque

Pour qu'on s'y retrouve, le tiers qui propose ou sollicite l'avantage est **toujours le même personnage**, déguisé selon la scène. Sa fiche est dans `characters/fiche_corrupteur.py`, avec l'aperçu `previews/fiche_corrupteur.jpg`. Pour l'utiliser dans un bloc : `corrupter("fournisseur", arms=..., expr=...)`.

**Invariants, jamais modifiés :**
- grand et mince ;
- nez long et pointu ;
- moustache en guidon ;
- cheveux noirs gominés avec une mèche argentée (quand ils sont visibles) ;
- pin's doré en tête de renard.

Aucun autre personnage ne porte cette combinaison.

**Déguisements :**

| Situation | Déguisement | Placé dans |
|---|---|---|
| 01 | Fournisseur (costume gris, cravate bordeaux) | Bloc 01 ✅ |
| 02 | Partenaire (veste en tweed, lunettes rouges) | Bloc 02 ✅ |
| 03 | Transitaire (gilet de chantier, casquette) | Bloc 11 ✅ |
| 04 | Délégué au congrès (nœud papillon) | Bloc 03 ✅ |
| 05 | Prestataire candidat, lié au membre du jury | Bloc 05 ✅ |
| 06 | Consultant (veste prune, lunettes) | Bloc 01 ✅ |
| 07 | Représentant associatif (bonnet, écharpe) | Bloc 06 ✅ |
| 08 | Intermédiaire (costume bleu nuit, lunettes de soleil relevées) | Bloc 02 ✅ |
| 09 | Vendeur des achats fractionnés | Bloc 05 ✅ |
| 10 | Incognito (imperméable, chapeau) | Bloc 09 ✅ |

**Indice supplémentaire en situation 02 :** le jeune candidat qui attend, et dont la photo figure sur le CV, a l'air de famille du corrupteur (mêmes cheveux, même mèche, même nez), sans moustache.

**À ne pas confondre** avec le personnage récurrent des gags (béret, écharpe orange, cheveux roux), qui cherche son badge.
