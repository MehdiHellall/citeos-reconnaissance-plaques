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
