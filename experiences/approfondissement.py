"""Approfondissement : familles independante_n et correlee_n (n = 12, 24, 48),
cibles à 70 %, 90 % et 100 % de l'optimum (arrondies à l'entier supérieur).

Protocole : pour chaque instance, cible et réglage, 3 graines (101, 202, 303)
et 300 tentatives par graine (voir commun.py), soit 900 tentatives au total.
Les instances sont des fichiers fixes (instances/*.json) et les tirages sont
pilotés par les graines : deux exécutions donnent exactement le même CSV.

Lancer depuis la racine : python -m experiences.approfondissement
"""

import math

from sacados.instance import charger

from .commun import ecrire_csv, mesurer_politique, total

FAMILLES = ["independante", "correlee"]
TAILLES = [12, 24, 48]
FRACTIONS = [0.70, 0.90, 1.00]
REGLAGES = [("uniforme", None, None), ("glouton", "densite", 0),
            ("softmax", "densite", 0.15)]


def main():
    lignes = []
    for fam in FAMILLES:
        for n in TAILLES:
            inst = charger(f"{fam}_{n}")
            for frac in FRACTIONS:
                cible = math.ceil(frac * inst["optimum"])
                for pol, crit, T in REGLAGES:
                    for l in mesurer_politique("approfondissement", inst, pol, crit, T, cible):
                        l["fraction_optimum"] = frac
                        lignes.append(l)
    ecrire_csv("approfondissement.csv", lignes,
               ["experience", "instance", "politique", "critere", "temperature",
                "fraction_optimum", "cible", "graine", "tentatives", "succes", "taux"])

    print("\nTaux de succès (total des 3 graines, 900 tentatives) :")
    print(f"  {'instance':16} {'frac':>5} {'cible':>6} {'uniforme':>9} {'glouton':>8} {'T=0,15':>7}")
    for fam in FAMILLES:
        for n in TAILLES:
            for frac in FRACTIONS:
                g = [l for l in lignes if l["instance"] ==
                     f"{fam}_{n}" and l["fraction_optimum"] == frac]
                t = [total([l for l in g if l["politique"] == p])[2]
                     for p, _, _ in REGLAGES]
                print(
                    f"  {fam}_{n:<4} {frac:5.0%} {g[0]['cible']:6} {t[0]:9.1%} {t[1]:8.1%} {t[2]:7.1%}")


if __name__ == "__main__":
    main()
