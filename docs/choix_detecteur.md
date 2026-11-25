# Choix du détecteur (étape 1 du plan)

Date : 2026-11-25 — comparaison limitée à trois photos françaises faciles du
[FrenchLicencePlateDataset](https://github.com/qanastek/FrenchLicencePlateDataset).
Les boîtes annotées (Pascal VOC) servent uniquement à vérifier la localisation (IoU ≥ 0,5).

| Photo | `epoch80.pt` (dépôt initial, imgsz 1280) | `best.pt` (ablanco1950, classe plaque) |
|---|---|---|
| AA-252-WS | localisée (IoU 0,85) + 1 faux positif dans le ciel | localisée (IoU 0,86) |
| CJ-447-RV | localisée (IoU 0,89) | localisée (IoU 0,93) |
| AL-193-VP | **non détectée** | localisée (IoU 0,86) |
| **Total** | **2/3** | **3/3** |

**Modèle retenu : `best.pt` du projet
[LicensePlate_Yolov8_Filters_PaddleOCR](https://github.com/ablanco1950/LicensePlate_Yolov8_Filters_PaddleOCR)**
(enregistré localement sous `models/best_ablanco.pt`, non versionné).

Remarques :
- Ce modèle possède deux classes (`license-plate`, `vehicle`) : on filtre `classes=[0]`.
- Sa licence GitHub est « Other » (non standard) : usage interne uniquement, non redistribué.
- `epoch80.pt` a été entraîné sur des plaques pakistanaises, ce qui explique probablement l'écart.

## Vérification OCR (PaddleOCR 3.7, `predict()`)

| Photo | Textes OCR bruts |
|---|---|
| AA-252-WS | `AA-252-WS`, `65` |
| CJ-447-RV | `CJ-447-RV`, `票程` |
| AL-193-VP | `AL·193-VP`, `国33`, `F` |

Le texte de la plaque est lu correctement ; les fragments parasites (département,
« F ») devront être écartés par la normalisation.

Note technique : PaddlePaddle 3.3.1 plante sur CPU avec oneDNN
(`ConvertPirAttribute2RuntimeAttribute not support`) ; il faut créer
`PaddleOCR(..., enable_mkldnn=False)`.

## Comment ces détecteurs ont été entraînés

**Aucun entraînement n'a été réalisé dans ce POC.** Les deux fichiers `.pt` sont
des modèles déjà entraînés par leurs auteurs, téléchargés et utilisés tels quels
(inférence seulement), conformément au plan.

### Principe

1. **Point de départ** : un YOLOv8 pré-entraîné sur COCO (objets du quotidien :
   voitures, personnes…). Il connaît déjà formes et textures, mais pas la notion de « plaque ».
2. **Ajustement (*fine-tuning*)** : on lui montre des photos où chaque plaque est
   entourée d'un rectangle annoté ; à chaque passage complet sur les images
   (*epoch*), ses poids sont corrigés pour que ses rectangles se rapprochent des annotations.
3. **Résultat** : un fichier de poids (`epoch80.pt`, `best.pt`) que le notebook charge.

Le modèle apprend une apparence (rectangle clair, caractères contrastés, sur un
véhicule), pas un texte ni un format : c'est pourquoi un détecteur entraîné sur
d'autres pays peut localiser des plaques françaises, sans garantie.

### Les deux modèles

| | `epoch80.pt` (dépôt initial, non retenu) | `best.pt` (ablanco1950, retenu) |
|---|---|---|
| Modèle de départ | YOLOv8n | YOLOv8, probablement taille « s » (le dépôt fournit `yolov8s.pt`) |
| Données d'entraînement | ≈ 1 000 images : 868 train / 92 val / 63 test (`CITEOS-reference/dataset.zip`) | Jeu public Roboflow [license-plates-us-eu](https://public.roboflow.com/object-detection/license-plates-us-eu/3), ≈ 245 images d'entraînement |
| Origine des plaques | **Pakistanaises** (déduit, voir ci-dessous) | **États-Unis et Europe** (selon l'auteur) |
| Paramètres | 80 epochs, images 1280 px, batch 1, Colab, août 2024 (lus dans le checkpoint) | ≈ 100 epochs sur ordinateur portable (selon le README de l'auteur) |
| Classes | `License_Plate` | `license-plate`, `vehicle` |

Niveau de certitude :
- `epoch80.pt` pakistanais : **déduction**. Le README ne nomme pas le pays, mais
  les résultats de test du dépôt (`CITEOS-reference/extracted_text`) contiennent
  `ICT VX-814 ISLAMABAD`, `LEA-16 1856`, `MNA-08 3685`, formats pakistanais.
  Les photos de `dataset.zip` n'ont pas été examinées.
- `best.pt` US/EU : **indiqué par l'auteur**. On ignore si le jeu contient des
  plaques françaises.

### Et le reste de la chaîne

- **PaddleOCR** n'a pas été entraîné sur des plaques : c'est le lecteur de texte
  généraliste de Baidu (modèles PP-OCRv6), utilisé tel quel. D'où les fragments
  parasites (`65`, `F`) que la normalisation écarte.
- **FrenchLicencePlateDataset** sert uniquement de **photos de test** : aucun
  modèle ne les a vues avant la démonstration. Vérifié le 2026-11-25 par
  empreinte perceptuelle (dHash 256 bits, robuste au redimensionnement) entre les
  211 photos françaises et les données d'entraînement des deux détecteurs :

  | Jeu d'entraînement | Images | Copie redimensionnée d'elle-même | Photo française la plus proche | Distance médiane |
  |---|---|---|---|---|
  | `best.pt` — `roboflow.zip` (dépôt ablanco1950) | 350 | 18/256 | 87/256 | 125/256 |
  | `epoch80.pt` — `dataset.zip` | 1 020 | 2/256 | 82/256 | 126/256 |

  Aucune paire n'approche le niveau d'une copie ; la paire la plus proche,
  vérifiée à l'œil, montre deux véhicules différents. Limite : un recadrage
  partiel d'une photo française dans les données d'entraînement ne serait pas
  forcément détecté par cette méthode (les images Roboflow sont des photos
  entières redimensionnées en 416×416).
- La comparaison ci-dessus porte sur **3 photos** : elle choisit un modèle pour
  la démo, elle ne mesure pas sa qualité.

Piste après le POC (hors périmètre actuel) : ajuster `best.pt` sur les 189 photos
d'entraînement du jeu français, puis évaluer sur ses 22 photos de test.
