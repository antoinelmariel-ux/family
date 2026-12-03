# Illustration — production par blocs

L'illustration est construite **bloc par bloc**, chaque bloc étant une zone du campus. Les blocs partagent le même kit graphique, puis on les assemble en un master unique.

> **Statut : exploration.** Ces blocs servent de maquette avancée : ils fixent la composition, la place des scènes, la densité et le ton. Ils permettent aussi de développer la page dès maintenant. La question de la production finale reste ouverte : réalisation par un illustrateur à partir de ce plan, ou poursuite de cette approche (voir `../PLAN.md`, Q2).

## Arborescence

| Chemin | Rôle |
|---|---|
| `kit/kit.py` | Kit commun : palette, projection, personnages paramétrables (`Person`, `rand_person`), objets, filtre « encre » et grain papier |
| `kit/render.js` | Rendu PNG d'un SVG avec Playwright : `node kit/render.js in.svg out.png [échelle] [x y l h]` |
| `blocks/blocNN_*.py` | Composition d'un bloc. Produit `blocNN.svg` et `blocNN.zones.json` |
| `previews/` | Aperçus JPEG des blocs |

Pour régénérer le bloc 01 :

```
python3 blocks/bloc01_admin.py && node kit/render.js blocks/bloc01.svg previews/bloc01.png
```

## Conventions communes (indispensables à la fusion)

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
| **Ligne 1** | **B01** Admin ouest : toit, Achats [01], Finance [06] ✅ | B02 Admin est : Dir. commerciale int. [08], RH [02] | B03 Centre de congrès [04] | B04 Laboratoire R&D |
| **Ligne 2** | B05 Admin ouest bas : salles de réunion [05], bureaux admin [09] | B06 Hall d'accueil des partenaires [07] et parvis | B07 Restaurant et terrasse | B08 Site de production |
| **Ligne 3** | B09 Allées et parking vélos [10] | B10 Jardins et circulation | B11 Quai logistique [03] | B12 Entrepôt |

**Fusion :** un script `assemble.py` (à écrire avec le bloc 02) reprend le contenu de chaque bloc, le décale à son origine et dessine les éléments de raccord. Ce sont les éléments à cheval sur deux blocs : ciel continu, arbres, allées, cloisons coupées. Il applique ensuite une seule fois le filtre « encre » et le grain papier sur l'ensemble.

## Bloc 01 — contenu

- **55 personnages.**
- **Situations à risque :** 01 (cadeau du fournisseur), 06 (prestation fictive : rapport aux pages blanches, carton « livrables » vide, tampon de validation levé).
- **Leurres :** anniversaire avec cadeau, remise d'un échantillon technique avec bordereau, manager qui félicite un collaborateur, documents contrôlés et validés, prestataire qui répare réellement l'éclairage.
- **Humour :** feuille emportée par le vent, trop de cafés, bourrage d'imprimante, pile de dossiers, chat endormi, sieste, personnage récurrent (béret, écharpe orange) qui cherche son badge.
