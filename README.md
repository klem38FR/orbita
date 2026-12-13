# Orbita

Jeu de stratégie spatiale en 3D isométrique stylisée, jouable dans le navigateur. On bâtit une économie sur des planètes en forme de diorama hexagonal, on fait progresser la recherche, on construit des flottes, on colonise plusieurs systèmes solaires et on démantèle les factions pirates.

## Lancer le jeu

**En ligne :** https://klem38fr.github.io/orbita/ (GitHub Pages, branche `main`, dossier racine).

En local :

Le jeu tient dans `index.html`, qui charge ses fichiers voisins (`models/`, `icons/`, `img/`). Il doit donc être servi par un serveur web : ouvert par double-clic (`file://`), Chrome bloque la lecture des modèles.

```bash
python3 -m http.server 8000
# puis ouvrir http://localhost:8000
```

Three.js (r128) est chargé depuis un CDN (cdnjs, avec jsdelivr et unpkg en secours). Sans WebGL, le jeu bascule sur un rendu isométrique 2D dessiné sur canvas, avec les mêmes règles. La partie est sauvegardée dans le `localStorage` du navigateur.

## Contenu du jeu

- **Planètes** : grille hexagonale, gisements de ferrite, de cristal et de glace (+50 % pour une mine posée dessus), roches inconstructibles. Les positions 4 à 8 de chaque système ont plus de cases.
- **Bâtiments** : foreuse de ferrite, mine de cristal, synthétiseur de deutérium, champ solaire, réacteur à fusion, silos, usine d'assemblage, laboratoire, chantier spatial, tourelle laser, canon ionique, bouclier planétaire. Chaque bâtiment peut être construit plusieurs fois (coût ×2 par exemplaire supplémentaire, ×1,5 pour les défenses) et s'améliore indépendamment, en parallèle.
- **Énergie** : champs solaires, réacteurs à fusion et satellites solaires, dont le rendement dépend de la température de la planète.
- **Recherche** : 10 technologies et 2 recherches « pivots » à choix exclusif.
- **Vaisseaux** : sonde, chasseur, cargo, croiseur, recycleur, vaisseau colonial, cuirassé. Combats résolus en 6 rounds, champs de débris recyclables.
- **Galaxie** : 3 systèmes de 15 planètes au départ (Aube, Kepra, Ombre). L'astrophysique requise pour coloniser augmente avec la distance. Le deutérium est plus productif sur les planètes éloignées de leur étoile et dans les systèmes lointains.
- **Pirates** : chaque système abrite au moins une planète occupée par une faction pirate. Il faut détruire son repaire pour coloniser la planète. Les repaires lancent environ deux raids par heure de jeu.
- **Expéditions** : événements à choix dans l'espace profond, avec une faible chance (2 %, 4 % avec une sonde) de découvrir un nouveau système solaire.
- **Victoires** : scientifique (Porte stellaire), militaire (tous les repaires détruits) ou économique (2 500 ressources par seconde).

Les valeurs d'équilibrage sont des propositions de départ, pas encore testées en partie réelle.

## Arborescence

| Chemin | Rôle |
|---|---|
| `index.html` | Le jeu complet (HTML, CSS, JavaScript) |
| `models/orbita.json` | Modèles 3D au format GLB encodé en base64, lus par le jeu |
| `models/orbita.glb` | Les mêmes modèles au format GLB, pour les ouvrir dans un outil 3D |
| `icons/*.png` | Icônes rendues dans Blender pour l'interface |
| `img/satellite.jpg` | Illustration du satellite solaire |
| `blender/blender_models.py` | Script Blender qui génère les 20 modèles (12 bâtiments, 7 vaisseaux, le satellite) |
| `blender/blender_icons.py` | Script Blender qui rend les icônes et exporte le GLB |

## Régénérer les modèles

Dans Blender (testé avec la version 5.3), exécuter `blender/blender_models.py`, puis `blender/blender_icons.py` après avoir adapté le dossier de sortie (`OUT`) en tête du script. Pour mettre à jour le jeu, encoder ensuite le GLB en JSON :

```bash
python3 -c "import json,base64;json.dump({'format':'glb-base64','data':base64.b64encode(open('models/orbita.glb','rb').read()).decode()},open('models/orbita.json','w'))"
```
