# Maintenance du jeu

Le jeu est **généré** : on ne modifie pas `dist/` à la main, on modifie les sources puis on relance la génération.

```
python3 tools/build.py          # régénère dist/ : un fichier par langue, environ 1 s
python3 -m pytest tests -q      # vérifie le résultat (environ 10 s ; le parcours navigateur demande node + Playwright)
```

`build.py` refuse de générer si une langue n'a pas tous ses textes, et liste ce qui manque.

## Modifier un texte

Tous les textes sont dans `content/<langue>.json` :

| Clé | Contenu |
|---|---|
| `ui` | Interface : accueil, règles, suspect, bonus, barre d'outils, fiches, liste, bilan |
| `areas` | Nom de chaque bloc de l'illustration (lu par les lecteurs d'écran : « Scène 12 : centre de congrès ») |
| `risks.s01` … `risks.s10` | Pour chaque situation : `title`, `scene` (ce que montre l'image), `why`, `reflex`, `hint` (indice de la liste) |
| `decoys` | Fausses pistes : `[titre, explication]` |
| `fun` | Détails amusants : une phrase |
| `badge` | Les six apparitions du collègue qui cherche son badge |

La règle 4 existe en deux versions : `ui.rules` (dernier point, pour l'accueil, où le suspect est sur l'écran suivant) et `ui.rules_last_sheet` (pour la fenêtre « Règles », où il est présenté plus bas). Modifier les deux ensemble.

**Nom du jeu en français** : `ui.brand_note` (« * La chasse à l'intégrité ») n'existe qu'en français. Quand il est présent, un astérisque suit le nom du jeu et la note s'affiche en petit sur le premier écran de l'accueil et en bas de la fenêtre « Règles ». Les autres langues n'ont pas besoin de cette clé (`OPTIONAL_UI` dans `build.py`).

**Étapes de l'accueil** : leur nombre est la constante `NSTEPS` de `build.py` ; le texte `ui.step` (« Étape {n} sur 5 ») doit suivre. Les illustrations de l'étape « outils » sont des recadrages de l'image, réglés par `TOOLS_LOUPE` et `TOOLS_ZOOM`.

Les marqueurs entre accolades (`{n}`, `{area}`) doivent rester tels quels : ils sont remplacés à la génération (`{n}` devient par exemple le compteur).

**Espagnol du Mexique** : `content/es-MX.json` ne contient que ce qui diffère de `es.json` (vocabulaire). Une clé absente est reprise de `es.json`. Pour une liste (`ui.rules`), il faut recopier la liste entière.

## Faire relire les textes des situations

```
python3 tools/export_textes.py fr      # ou en, de, es, es-MX, nl-BE, cs
```

Produit `docs/relecture/situations-<langue>.md` et `.docx` : pour chaque situation, la scène, pourquoi c'est un risque, le bon réflexe et l'indice de la liste. Les corrections se reportent ensuite dans `content/<langue>.json` (le fichier Word n'est pas relu par le jeu), puis on relance `build.py`.

## Ajouter une référence du Code de conduite ou un contact

Les fiches n'affichent plus d'emplacement « à compléter » (retiré à la demande du porteur). Pour ajouter plus tard une référence propre à chaque situation :

1. ajouter dans chaque `risks.sXX` une clé (par exemple `code`) avec la référence, dans chaque langue ;
2. dans `tools/build.py`, fonction `panel()`, ajouter un quatrième bloc dans `<div class="rkeys">` (et, si besoin, un lien `<a href="…">` vers la ressource interne ; jamais un lien `#…`) ;
3. ajouter la clé à la vérification `check()` pour qu'aucune langue ne l'oublie.

## Modifier ou ajouter une zone cliquable

Les zones viennent de l'illustration : chaque script de bloc (`art/blocks/blocNN_*.py`) les déclare avec `zone(id, type, libellé, x0, y0, x1, y1)`. `python3 art/assemble.py` les rassemble dans `art/master.zones.json`.

Après un changement de l'illustration ou des zones :

```
python3 art/assemble.py          # illustration complète et zones
python3 tools/make_assets.py     # images du jeu (assets/)
python3 tools/build.py           # pages
```

Une nouvelle zone doit avoir un texte dans chaque langue (section `decoys`, `fun`, `badge` ou `risks` selon son type), sinon `build.py` s'arrête et indique ce qui manque.

## Ajouter une langue

1. Copier `content/en.json` en `content/<code>.json`, traduire, et mettre à jour `lang` et `name`.
2. Ajouter la langue à la liste `LANGS` en tête de `tools/build.py` (suffixe du fichier produit, code `lang` HTML, nom du fichier de textes).
3. Ajouter la langue à `LANGS` dans `tests/test_jeu.py`.

**Polices et alphabets** : Roboto est embarquée en deux sous-ensembles (`assets/fonts/`, fichiers de `@fontsource/roboto` 5.3.1). Le sous-ensemble latin couvre le français, l'anglais, l'allemand, l'espagnol et le néerlandais. Le sous-ensemble « latin étendu » (č, ř, ě, ů…) n'est ajouté qu'aux pages dont les textes en ont besoin (`needs_latin_ext()` dans `build.py`), aujourd'hui le tchèque : il alourdit le fichier d'environ 60 Ko. Une langue dans un autre alphabet (grec, cyrillique…) demanderait d'ajouter le sous-ensemble correspondant de la même façon.

## Comment fonctionne la page (sans JavaScript)

| Fonction | Mécanisme |
|---|---|
| Scène trouvée | Une case à cocher par scène (`#t-<id>`), invisible, cliquée à travers la zone. Une fois cochée, elle le reste jusqu'à « Recommencer ». |
| Fiche ouverte ou fermée | Une seconde case par scène (`#c-<id>`, cochée par défaut). La fiche s'affiche quand les deux sont cochées ; « Retour à l'illustration » décoche la seconde ; un clic sur la zone la recoche. |
| Compteur | Compteurs CSS (`counter-increment` sur les cases cochées), affichés après les zones dans le document. |
| Accueil | Visible tant que la case `#intro` est cochée (elle l'est au chargement) ; c'est le bouton « Passer l'introduction / Commencer l'exploration ». Les étapes suivent les boutons radio `#step-1` … `#step-5` (pastilles 1 à 5, flèches du clavier) ; « Précédent » et « Suivant » sont des étiquettes de ces boutons. |
| Règles, liste, bilan | Fenêtres natives du navigateur (attribut `popover`), ouvertes et fermées par des boutons `popovertarget`. Touche Échap et clic à côté pour fermer. |
| Fin de partie, liste, solutions | Sélecteur `:has()` sur le formulaire (règles générées par `build.py`). |
| Aucun lien | La page ne contient aucun lien (`href`) : SharePoint (et d'autres hébergeurs) affiche les pages HTML dans un cadre isolé où les liens partent vers un nouvel onglet. Il n'y a pas non plus de choix de langue : un fichier par langue. Un test le vérifie. |
| Loupe | Une grille de petites cases couvre l'illustration ; la case survolée affiche un disque qui reprend l'image agrandie au bon endroit. La loupe saute de case en case (environ 30 px à ×1) au lieu de suivre le pointeur au pixel près. |
| Recommencer | Bouton `reset` du formulaire. |

Navigateurs : il faut un navigateur récent (fenêtres `popover` : Chrome et Edge 114+, Safari 17+, Firefox 125+ ; sélecteur `:has()` : Chrome et Edge 105+, Safari 15.4+, Firefox 121+). La page n'a été testée automatiquement que dans Chromium.

## Publication sur SharePoint

Déposer le fichier de la langue voulue (`dist/integrity-hunt-<langue>.html`) : il se suffit à lui-même et ne dépend d'aucun autre fichier. Le test `test_parcours_navigateur[…sharepoint]` rejoue une partie dans une simulation de cet affichage (cadre isolé, scripts interdits, liens forcés vers un nouvel onglet) ; ce n'est pas un test sur un vrai SharePoint.
