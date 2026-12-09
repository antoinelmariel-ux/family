# The Integrity Hunt — « Où se cache le risque ? »

Jeu d'observation anticorruption du LFB : une grande illustration d'un campus pharmaceutique où se cachent dix situations à risque. Page HTML/CSS autonome, **sans JavaScript**, en sept langues : français, anglais, allemand, espagnol, espagnol du Mexique, néerlandais de Belgique, tchèque.

Ce dossier est indépendant du reste du dépôt.

## Ouvrir le jeu

- `dist/integrity-hunt-<langue>.html` : un fichier par langue (`integrity-hunt-fr.html`, `integrity-hunt-en.html`, `-de`, `-es`, `-es-mx`, `-nl-be`, `-cs`). Chaque fichier est autonome (images et polices incluses, environ 2,3 Mo) et ne propose aucun choix de langue : on diffuse à chaque public le fichier de sa langue.

Aucune connexion extérieure, aucun cookie, aucune donnée collectée. La progression n'est pas conservée d'une visite à l'autre.

## Ce que contient le jeu

| Élément | Fonctionnement |
|---|---|
| Accueil en 5 étapes | Titre et présentation ; règles ; présentation du suspect (portrait et ses 4 signes distinctifs) ; outils pour explorer la scène (loupe et zoom, illustrés par des recadrages de l'image) ; défi bonus (le collègue qui a perdu son badge). Bouton « Passer l'introduction » à chaque étape ; « Règles » dans la barre pour relire les règles. |
| Exploration | Zoom ×1 à ×4 ; loupe au survol de la souris (désactivable, absente sur écran tactile). |
| Scènes cliquables (63) | 10 situations à risque, 21 fausses pistes, 26 détails amusants, 6 apparitions du collègue au badge. Chaque scène trouvée ouvre sa fiche et **reste marquée** (cadre et pastille de couleur selon le type). La zone d'une scène trouvée rouvre sa fiche. Rien ne trahit les zones au survol. |
| Fiches des situations | Lues dans l'ordre, numérotées : 1. la scène (encadrée, à côté de l'extrait agrandi), 2. pourquoi c'est un risque, 3. le bon réflexe. Fenêtres limitées à la hauteur de l'écran (elles défilent à l'intérieur si besoin). |
| Compteur | Situations trouvées sur 10, en haut à gauche. |
| Liste des situations | Situations trouvées (explication à relire) ; pour les autres, un indice sur le lieu ; option « Afficher les solutions » ; compteurs bonus ; « Recommencer ». |
| Fin | Bandeau dès que les dix situations sont trouvées ; bilan (accessible à tout moment depuis la liste) : message final, ce qu'il faut retenir, bilan de l'exploration. |
| Accessibilité | Tout se fait au clavier (Tab, Espace, flèches pour le zoom et les étapes de l'accueil, Échap pour fermer la liste, les règles et le bilan) ; textes alternatifs ; animations coupées si le système le demande. |
| SharePoint | Fonctionne dans l'aperçu HTML de SharePoint (aucun lien, voir `docs/MAINTENANCE.md`). |

## Fichiers

| Fichier | Contenu |
|---|---|
| [`PLAN.md`](PLAN.md) | Plan de projet : points bloquants, lots, conception, architecture, planning, risques, journal des décisions |
| [`brief/BRIEF.md`](brief/BRIEF.md) | Brief créatif et technique de référence |
| [`docs/MAINTENANCE.md`](docs/MAINTENANCE.md) | Modifier un texte, une zone ou une langue, puis régénérer |
| `content/<langue>.json` | Tous les textes, une langue par fichier (`es-MX.json` ne contient que les écarts avec `es.json`) |
| `src/styles.css` | Feuille de style du jeu (couleurs corporate LFB 2026 en tête de fichier) |
| `assets/fonts/` | Police Roboto embarquée (licence SIL OFL 1.1, `OFL-Roboto.txt`), sous-ensembles latin et latin étendu (tchèque) ; Arial à défaut |
| `tools/build.py` | Génère `dist/` (Python standard, sans dépendance) |
| `tools/make_assets.py` | Prépare les images (`assets/`) à partir de l'illustration |
| `art/` | Illustration en blocs SVG et zones cliquables (voir [`art/README.md`](art/README.md)) |
| `tests/` | Tests du jeu généré (`python3 -m pytest tests -q`) |
| `dist/` | Livrable généré : ne pas modifier à la main (voir `docs/MAINTENANCE.md`) |
