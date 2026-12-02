"""Chargement des instances JSON du dossier instances/."""

import json
from pathlib import Path

DOSSIER_INSTANCES = Path(__file__).resolve().parent.parent / "instances"


def charger(nom):
    """Charge l'instance `nom` (ex. "cours_3") et renvoie un dictionnaire.

    Champs utiles : "capacite" (K), "cible" (V), "optimum",
    "objets" (liste de couples [poids, valeur]), "noms" (facultatif).
    """
    chemin = DOSSIER_INSTANCES / f"{nom}.json"
    with open(chemin, encoding="utf-8") as f:
        instance = json.load(f)
    # Objets prend la forme de tuples (poids, valeur) : ne pas modifier
    instance["objets"] = [tuple(o) for o in instance["objets"]]
    if "noms" not in instance:
        instance["noms"] = [str(i) for i in range(len(instance["objets"]))]
    return instance
