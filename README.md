# CITEOS — Reconnaissance de plaques

Prototype de détection et de lecture de plaques d’immatriculation françaises avec YOLOv8 et PaddleOCR.

À partir d’une photo, le programme lit la plaque et recherche le type de véhicule (électrique ou non) dans une **table fictive**. La démonstration porte sur six images.

## Utilisation

Suivre le [guide d’installation](docs/installation.md), puis lancer le notebook :

```bash
.venv/bin/jupyter lab poc_identification_vehicule.ipynb
```

Exécuter toutes les cellules pour afficher les résultats.

Les choix techniques sont détaillés dans [ce document](docs/choix_detecteur.md).
