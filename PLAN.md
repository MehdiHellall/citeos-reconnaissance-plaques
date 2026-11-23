# POC d’identification véhicule — YOLOv8 + PaddleOCR

## Objectif retenu

Construire en **un à deux jours** un notebook Jupyter destiné à l’équipe technique. Sur quelques photos réelles de plaques françaises au format **AA-123-AA**, il montrera :

**Photo → détection de plaque → recadrage → OCR → normalisation → consultation d’une table simulée → électrique / non électrique.**

Le POC sera illustratif : aucun objectif de précision ou de vitesse n’est imposé. La motorisation affichée sera explicitement fictive.

## Réalisation proposée

**1. Préparer l’environnement et vérifier le détecteur — première demi-journée**

- Partir du [dépôt fourni](https://github.com/AbdulRehman-git/license-plate-detection-YOLOv8-PaddleOCR), en conservant sa licence et sa référence.
- Créer un environnement Python **3.12**, avec Ultralytics, PaddleOCR, PaddlePaddle CPU, OpenCV, pandas, matplotlib et Jupyter.
- Adapter le code Colab à une exécution locale : chemins relatifs, imports complets, chargement des modèles une seule fois. Utiliser l’API actuelle `predict()` de PaddleOCR et figer les versions après un premier essai concluant. [Documentation officielle](https://www.paddleocr.ai/main/en/quick_start.html)
- Essayer `epoch80.pt` sur trois photos françaises faciles. Si la localisation est insuffisante, comparer avec le `best.pt` du [projet de détection internationale](https://github.com/ablanco1950/LicensePlate_Yolov8_Filters_PaddleOCR). Garder celui qui localise correctement le plus de plaques ; à égalité, conserver celui du dépôt initial.
- Limiter cette comparaison à une heure. Aucun entraînement dans cette version.

**2. Constituer les exemples et intégrer la chaîne — seconde demi-journée**

Préparer six cas :

- Une plaque associée à « électrique ».
- Une plaque associée à « non électrique ».
- Une plaque lisible absente de la table.
- Une photo avec un angle plus marqué.
- Une photo assombrie pour illustrer une difficulté de luminosité, signalée comme transformée.
- Une image sans plaque visible.

Chercher les photos en priorité dans le [jeu de plaques françaises](https://github.com/qanastek/FrenchLicencePlateDataset), en sélectionnant uniquement le format retenu. Conserver la provenance et la transcription manuelle de chaque exemple.

Implémenter le traitement sur les images complètes : détection YOLOv8, recadrage depuis l’original, OCR puis normalisation. Les annotations et noms de fichiers ne doivent jamais servir à produire la plaque reconnue.

**3. Stabiliser la démonstration — deuxième jour si nécessaire**

- Présenter les résultats et les cas d’échec clairement.
- Relancer le notebook depuis un noyau neuf.
- Télécharger les modèles et préparer les photos avant la présentation afin que la démonstration fonctionne hors ligne.
- Documenter installation, lancement, modèle retenu et limites.

## Notebook et interfaces

Le livrable principal sera `poc_identification_vehicule.ipynb`, organisé en cellules : configuration, chargement, fonctions, démonstration photo par photo, tableau récapitulatif.

Deux fonctions permettront de remplacer facilement la simulation par le travail de ton camarade :

- `analyser_image(chemin)` : renvoie les plaques détectées, avec coordonnées, texte OCR brut, plaque normalisée, scores et durée.
- `rechercher_vehicule(plaque)` : consulte `vehicules_demo.csv`, contenant les colonnes `plaque` et `type_vehicule`.

Pour chaque plaque, afficher l’image encadrée, le recadrage, le texte brut, le texte normalisé, le type simulé et le temps mesuré. Traiter séparément les plaques lorsqu’une photo en contient plusieurs.

La normalisation mettra le texte en majuscules, retirera les séparateurs et reformatera une lecture compatible en `AA-123-AA`. Conserver le texte brut pour rendre les erreurs visibles.

Distinguer explicitement :

- **Aucune plaque détectée**.
- **Lecture vide, ambiguë ou incompatible avec le format**.
- **Plaque lue mais absente de la table**.
- **Plaque trouvée : type simulé**.

Une plaque inconnue ou illisible ne sera jamais classée automatiquement comme « non électrique ».

## Vérification et critères de réussite

Le POC sera prêt lorsque :

- Le notebook s’exécute entièrement sur PC depuis un noyau neuf.
- Les deux catégories simulées et le cas « absent de la table » sont démontrés.
- Les exemples difficiles produisent un résultat ou un échec explicite, sans interrompre l’exécution.
- Les résultats proviennent réellement de YOLOv8 et PaddleOCR ; aucune lecture n’est remplacée manuellement.
- Les durées affichées correspondent au traitement mesuré, avec le chargement initial des modèles indiqué séparément.

Les exemples seront sélectionnés pour expliquer le fonctionnement : ils ne constitueront pas un benchmark. Les **83,5 % et 1,713 s sur Raspberry Pi 4** resteront des résultats bibliographiques de [l’étude de référence](https://www.techscience.com/cmc/v88n3/68153/html).

Le périmètre exclut le Raspberry Pi, la vidéo, la caméra en direct, la vraie base d’immatriculations, la branche gauche et les décisions d’alerte.
