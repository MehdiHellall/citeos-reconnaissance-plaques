# CITEOS — POC d'identification véhicule (YOLOv8 + PaddleOCR)

Notebook de démonstration pour l'équipe technique :

**Photo → détection de plaque (YOLOv8) → recadrage → OCR (PaddleOCR) → normalisation `AA-123-AA` → table simulée → électrique / non électrique**

Le POC est illustratif : six photos choisies pour expliquer le fonctionnement, sans objectif de précision ni de vitesse. La motorisation affichée provient d'une **table fictive** (`vehicules_demo.csv`). Le plan détaillé est dans [`PLAN.md`](PLAN.md).

## Contenu

| Chemin | Rôle |
|---|---|
| `poc_identification_vehicule.ipynb` | Livrable principal : configuration, chargement, fonctions, démonstration photo par photo, tableau récapitulatif, test d'une photo personnelle |
| `vehicules_demo.csv` | Table fictive `plaque,type_vehicule` |
| `scripts/preparer_exemples.py` | Construit `exemples/` (6 photos + `provenance.csv`) à partir du jeu de données |
| `exemples/provenance.csv` | Provenance, cas illustré, transcription manuelle et transformation de chaque photo |
| `docs/choix_detecteur.md` | Comparaison `epoch80.pt` / `best.pt` et justification du modèle retenu |
| `requirements.txt`, `requirements-lock.txt` | Dépendances directes figées / environnement complet |
| `CITEOS-reference/` | Projet de référence d'origine (licence MIT), conservé tel quel |

Non versionnés (licences tierces, voir plus bas) : `.venv/`, `data/`, `models/`, les photos de `exemples/`.

## Tester le POC

Cloner le dépôt GitHub, puis entrer dans le dossier du projet :

```bash
git clone https://github.com/MehdiHellall/citeos-reconnaissance-plaques.git
cd citeos-reconnaissance-plaques
```

Toutes les commandes suivantes se lancent dans un terminal, **depuis ce dossier**.

### A. Installation — une seule fois (≈ 10 min, Internet nécessaire)

Il faut environ 5 Go d'espace disque. Testé sous Linux ; sous Windows, remplacer `.venv/bin/` par `.venv\Scripts\` dans les commandes.

**1. Installer `uv`**, l'outil qui crée l'environnement Python :

```bash
# Linux / macOS
curl -LsSf https://astral.sh/uv/install.sh | sh
# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Fermer puis rouvrir le terminal, et vérifier : `uv --version`.

**2. Créer l'environnement Python 3.12 et installer les bibliothèques :**

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt
```

**3. Télécharger le détecteur de plaques :**

```bash
mkdir models
curl -L -o models/best_ablanco.pt https://raw.githubusercontent.com/ablanco1950/LicensePlate_Yolov8_Filters_PaddleOCR/main/best.pt
```

**4. Télécharger les photos et préparer les 6 exemples :**

```bash
git clone --depth 1 https://github.com/qanastek/FrenchLicencePlateDataset data/FrenchLicencePlateDataset
.venv/bin/python scripts/preparer_exemples.py
```

Message attendu : `6 exemples écrits dans …/exemples`.

### B. Lancer la démonstration

```bash
.venv/bin/jupyter lab poc_identification_vehicule.ipynb
```

Le notebook s'ouvre dans le navigateur. Menu **Kernel → Restart Kernel and Run All Cells**, puis faire défiler : chaque photo s'affiche avec la plaque encadrée, le recadrage, le texte lu et le résultat. Le tableau récapitulatif est en bas. Durée : environ 15 s.

Au tout premier lancement, PaddleOCR télécharge ses modèles (quelques dizaines de Mo). Ensuite **tout fonctionne hors ligne** (vérifié sans réseau).

### C. Tester avec sa propre photo

Dans la section **« 6. Tester une autre photo »** du notebook, remplacer le chemin :

```python
MA_PHOTO = "exemples/cas_1.jpg"   # ← mettre ici le chemin de votre photo
```

puis exécuter la cellule (**Maj + Entrée**). Le chemin peut être absolu (`/home/moi/Images/voiture.jpg`). Pour qu'une plaque apparaisse comme « électrique » ou « non électrique », l'ajouter dans `vehicules_demo.csv` puis relancer tout le notebook.

### En cas de problème

| Message | Solution |
|---|---|
| `… manquant : voir README.md` | Une étape de la partie A n'a pas été faite (modèle, photos ou table absents). |
| `No interpreter found for Python 3.12` | `uv python install 3.12`, puis refaire l'étape 2. |
| `jupyter: command not found` | Utiliser le chemin complet `.venv/bin/jupyter`, depuis le dossier du projet. |
| Plantage PaddleOCR `ConvertPirAttribute2RuntimeAttribute` | Vérifier que la cellule de chargement contient bien `enable_mkldnn=False`. |

## Modèle retenu

`best.pt` de [LicensePlate_Yolov8_Filters_PaddleOCR](https://github.com/ablanco1950/LicensePlate_Yolov8_Filters_PaddleOCR) : il localise 3 plaques françaises sur 3 contre 2 sur 3 pour `epoch80.pt` (entraîné sur des plaques pakistanaises). Détails dans [`docs/choix_detecteur.md`](docs/choix_detecteur.md). Aucun entraînement n'a été réalisé.

OCR : PaddleOCR 3.7 (`predict()`, modèles PP-OCRv6), créé avec `enable_mkldnn=False` pour contourner un plantage de PaddlePaddle 3.3 sur CPU.

## Interfaces pour brancher la vraie base

- `analyser_image(chemin)` → plaques détectées avec boîte, score de détection, texte OCR brut, scores OCR, plaque normalisée, motif de rejet et durées.
- `rechercher_vehicule(plaque)` → `"électrique"`, `"non électrique"` ou `None` si la plaque est inconnue. Remplacer son corps suffit ; une plaque inconnue ou illisible n'est jamais classée « non électrique ».

Statuts affichés : `AUCUNE_PLAQUE`, `LECTURE_INVALIDE` (vide, ambiguë ou format incompatible), `ABSENTE_TABLE`, `TROUVEE`.

## Limites

- Six exemples choisis : ce n'est pas un benchmark. Les 83,5 % et 1,713 s sur Raspberry Pi 4 restent des résultats bibliographiques de [l'étude de référence](https://www.techscience.com/cmc/v88n3/68153/html).
- Seul le format SIV `AA-123-AA` est reconnu ; aucune correction des confusions OCR (O/0, I/1…).
- La photo assombrie n'est pas détectée : c'est la difficulté de luminosité que le cas illustre.
- Hors périmètre : Raspberry Pi, vidéo, caméra en direct, vraie base d'immatriculations, décisions d'alerte.

## Licences et provenance

- `CITEOS-reference/` : © Abdul Rehman, licence MIT ([dépôt d'origine](https://github.com/AbdulRehman-git/license-plate-detection-YOLOv8-PaddleOCR)).
- `best.pt` : projet ablanco1950, licence GitHub « Other » — usage interne, non redistribué ici.
- Photos : [FrenchLicencePlateDataset](https://github.com/qanastek/FrenchLicencePlateDataset) (qanastek), dépôt sans licence — usage interne, photos non versionnées ; le notebook est versionné **sans sorties** pour la même raison.
