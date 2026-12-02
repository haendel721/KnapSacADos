"""Partie 3 : balayage de la température sur compromis_10.

Lancer depuis la racine : python -m experiences.partie3
(puis python -m experiences.courbe pour tracer la figure)

"""

import math

from sacados.instance import charger

from .commun import ecrire_csv, mesurer_politique, scores_normalises, total

TEMPERATURES = [0.08, 0.17, 0.33, 0.71, 2]


def taux_theorique(objets, T):
    """Probabilité exacte de succès d'une tentative sur compromis_10.

    Le seul témoin est {B, C}. Il faut :
      1. tirer B ou C au 1er tirage (A remplit le sac : plus rien ne tient) ;
      2. tirer l'autre au 2e tirage, parmi C et les sept objets D
         (A ne tient plus : 3 + 4 > 6).
    T = None -> uniforme ; T = 0 -> glouton.
    Sert uniquement à confronter les mesures à la théorie.
    q désigne les scores normalisés des objets (densité).
    """
    q = scores_normalises(objets, "densite")
    qA, qB, qD = q[0], q[1], q[3]
    if T is None:
        return (2 / 10) * (1 / 8)
    if T == 0:
        return 0.0

    # le max des scores normalisés vaut 1
    def a(x): return math.exp((x - 1.0) / T)
    p1 = 2 * a(qB) / (a(qA) + 2 * a(qB) + 7 * a(qD))
    p2 = a(qB) / (a(qB) + 7 * a(qD))
    return p1 * p2


def main():
    inst = charger("compromis_10")
    lignes = mesurer_politique("partie3", inst, "uniforme", None, None)
    lignes += mesurer_politique("partie3", inst, "glouton", "densite", 0)
    for T in TEMPERATURES:
        lignes += mesurer_politique("partie3", inst, "softmax", "densite", T)
    ecrire_csv("partie3_compromis10.csv", lignes)

    print("\ncompromis_10 — total des 3 graines (300 tentatives chacune) :")
    print(f"  {'réglage':22} {'succès':>9} {'taux':>7} {'théorie':>8}")
    reglages = [("uniforme", None), ("glouton", 0)] + \
        [("softmax", T) for T in TEMPERATURES]
    for pol, T in reglages:
        groupe = [l for l in lignes if l["politique"] == pol
                  and (l["temperature"] == ("" if T is None else T))]
        s, t, taux = total(groupe)
        nom = pol if T is None else f"{pol} T={T}"
        print(
            f"  {nom:22} {s:>4}/{t:<4} {taux:7.4f} {taux_theorique(inst['objets'], T):8.4f}")


if __name__ == "__main__":
    main()
