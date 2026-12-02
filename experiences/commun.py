"""Outils communs aux expériences : protocole, politiques et écriture CSV."""

import csv
from pathlib import Path

from sacados.solveur import mesurer
from sacados.tirage import normaliser, qualites

GRAINES = [101, 202, 303]
TENTATIVES = 300
DOSSIER_RESULTATS = Path(__file__).resolve().parent.parent / "resultats"

COLONNES = ["experience", "instance", "politique", "critere", "temperature",
            "cible", "graine", "tentatives", "succes", "taux"]


def scores_normalises(objets, critere):
    """Qualités selon le critère, normalisées min-max une fois par instance."""
    return normaliser(qualites(objets, critere))


def mesurer_politique(experience, instance, politique, critere, T, cible=None):
    """Mesure une politique sur une instance pour chaque graine.

    politique : "uniforme", "glouton" ou "softmax"
    Renvoie une liste de lignes CSV (une par graine).
    """
    objets, K = instance["objets"], instance["capacite"]
    V = instance["cible"] if cible is None else cible
    scores = None if politique == "uniforme" else scores_normalises(objets, critere)
    lignes = []
    for g in GRAINES:
        succes = mesurer(objets, K, V, g, TENTATIVES, scores, T)
        lignes.append({
            "experience": experience,
            "instance": instance["nom"],
            "politique": politique,
            "critere": critere or "",
            "temperature": "" if T is None else T,
            "cible": V,
            "graine": g,
            "tentatives": TENTATIVES,
            "succes": succes,
            "taux": round(succes / TENTATIVES, 4),
        })
    return lignes


def ecrire_csv(nom_fichier, lignes, colonnes=COLONNES):
    DOSSIER_RESULTATS.mkdir(exist_ok=True)
    chemin = DOSSIER_RESULTATS / nom_fichier
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=colonnes)
        w.writeheader()
        w.writerows(lignes)
    print(f"-> {chemin.relative_to(DOSSIER_RESULTATS.parent)}")


def total(lignes):
    """Total des succès / total des tentatives (et taux) sur un groupe de lignes."""
    s = sum(l["succes"] for l in lignes)
    t = sum(l["tentatives"] for l in lignes)
    return s, t, s / t
