"""Prépare les six photos de démonstration dans exemples/ à partir du
FrenchLicencePlateDataset (cloné dans data/), sans rien télécharger.

Usage (depuis la racine du dépôt) :
    git clone --depth 1 https://github.com/qanastek/FrenchLicencePlateDataset data/FrenchLicencePlateDataset
    .venv/bin/python scripts/preparer_exemples.py

Les noms de fichiers source contiennent la plaque : ils servent uniquement à
retrouver la photo et à documenter la transcription manuelle. Les fichiers
produits portent des noms neutres (cas_1.jpg …) pour que rien dans le chemin
ne puisse « souffler » la plaque au pipeline.
"""
from pathlib import Path
import csv
import shutil
import cv2
import numpy as np

RACINE = Path(__file__).resolve().parent.parent
SOURCE = RACINE / "data" / "FrenchLicencePlateDataset" / "pascal-voc" / "train" / "Images"
SORTIE = RACINE / "exemples"
URL_DEPOT = "https://github.com/qanastek/FrenchLicencePlateDataset"


def assombrir(img):
    """Simule une faible luminosité : gamma 2,2 puis réduction à 35 %."""
    x = (img.astype(np.float32) / 255.0) ** 2.2 * 0.35
    return (x * 255).clip(0, 255).astype(np.uint8)


def haut_sans_plaque(img):
    """Garde les 35 % supérieurs de l'image (ciel, lampadaire) : aucune plaque visible."""
    return img[: int(img.shape[0] * 0.35)]


# (fichier produit, fichier source, transcription manuelle, cas illustré, transformation)
CAS = [
    ("cas_1.jpg", "CJ-447-RV.jpg", "CJ-447-RV", "Plaque associée à « électrique »", None),
    ("cas_2.jpg", "CA-188-VG.jpg", "CA-188-VG", "Plaque associée à « non électrique »", None),
    ("cas_3.jpg", "BT-254-HA.jpg", "BT-254-HA", "Plaque lisible absente de la table", None),
    ("cas_4.jpg", "AL-333-SM.jpg", "AL-333-SM", "Angle de prise de vue marqué", None),
    ("cas_5.jpg", "BH-109-XW.jpg", "BH-109-XW", "Faible luminosité (photo assombrie)", assombrir),
    ("cas_6.jpg", "AA-252-WS.jpg", "", "Image sans plaque visible", haut_sans_plaque),
]


def main():
    SORTIE.mkdir(exist_ok=True)
    lignes = []
    for nom, source, transcription, cas, transfo in CAS:
        if not (SOURCE / source).exists():
            raise FileNotFoundError(f"{SOURCE / source} introuvable : cloner le jeu de données d'abord.")
        if transfo is None:
            # Copie à l'identique : ré-encoder le JPEG modifierait les pixels (et la lecture OCR).
            shutil.copyfile(SOURCE / source, SORTIE / nom)
        else:
            img = transfo(cv2.imread(str(SOURCE / source)))
            cv2.imwrite(str(SORTIE / nom), img, [cv2.IMWRITE_JPEG_QUALITY, 95])
        lignes.append({
            "fichier": nom,
            "cas": cas,
            "transcription_manuelle": transcription,
            "source": f"{URL_DEPOT} — pascal-voc/train/Images/{source}",
            "transformation": transfo.__doc__.strip() if transfo else "aucune",
        })
    with open(SORTIE / "provenance.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=lignes[0].keys())
        w.writeheader()
        w.writerows(lignes)
    print(f"{len(lignes)} exemples écrits dans {SORTIE}")


if __name__ == "__main__":
    main()
