""" 
Partie 1 : premier contrôle sur cours_3 et solveur à budget.

"""


import random

from sacados.instance import charger
from sacados.solveur import solveur_budget
from sacados.validation import valider

from .commun import GRAINES, TENTATIVES, ecrire_csv, mesurer_politique, total

BUDGET = 300


def main():
    cours = charger("cours_3")
    objets, K, V = cours["objets"], cours["capacite"], cours["cible"]

    print("Question 1 — verdicts du validateur sur cours_3 :")
    for ens in ([0, 1], [0], [1, 2]):
        noms = "{" + ", ".join(cours["noms"][i] for i in ens) + "}"
        print(f"  {noms:8} -> {valider(objets, K, V, ens)[1]}")

    print(f"\nPremier contrôle : tentative uniforme, {TENTATIVES} tentatives par graine")
    lignes = mesurer_politique("partie1", cours, "uniforme", None, None)
    for l in lignes:
        print(f"  graine {l['graine']} : {l['succes']}/{l['tentatives']} = {l['taux']:.3f}")
    s, t, taux = total(lignes)
    print(f"  total : {s}/{t} = {taux:.4f}   (prédiction : 2/3 = 0.6667)")
    ecrire_csv("partie1_cours3.csv", lignes)

    print(f"\nSolveur à budget ({BUDGET} tentatives max) :")
    resultats = []
    for nom in ("cours_3", "impossible_3"):
        inst = charger(nom)
        for g in GRAINES:
            rep, temoin, n = solveur_budget(inst["objets"], inst["capacite"],
                                            inst["cible"], random.Random(g), BUDGET)
            noms = "" if temoin is None else "{" + ", ".join(inst["noms"][i] for i in sorted(temoin)) + "}"
            print(f"  {nom:13} graine {g} : {rep:8} après {n:3} tentative(s) {noms}")
            resultats.append({"instance": nom, "cible": inst["cible"], "graine": g,
                              "budget": BUDGET, "reponse": rep,
                              "tentatives_utilisees": n, "temoin": noms})
    ecrire_csv("partie1_solveur_budget.csv", resultats,
               ["instance", "cible", "graine", "budget", "reponse",
                "tentatives_utilisees", "temoin"])


if __name__ == "__main__":
    main()
