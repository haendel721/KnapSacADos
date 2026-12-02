"""Partie 2 : vérification du tirage pondéré et mesures sur qualite_6.
    RAppelons que qualite_6 est un petit problème de sac à dos avec 6 objets, poids et valeurs
    choisis pour que les objets 0, 1 et 2 soient les meilleurs selon
    - la valeur brute (objets 0, 1, 2) ;
    - la densité brute (objets 0, 1, 2) ;
    - la densité normalisée (objets 0, 1, 2).
    On peut donc vérifier que le tirage pondéré avec T = 0,10 tire
    les objets 0, 1 et 2 avec des fréquences proches de celles calculées par la fonction probabilites_softmax() de sacados/tirage.py.
    On peut aussi mesurer les performances de trois politiques sur qualite_6 :
    - uniforme : tirage uniforme parmi les candidats ;
    - glouton valeur : tirage uniforme parmi les candidats de score maximal selon la valeur brute ;
    - glouton densité : tirage uniforme parmi les candidats de score maximal selon la densité brute.
    Les scores sont normalisés pour que les résultats soient comparables à ceux de la partie 1.
    Les mesures sont faites sur 3 graines différentes,
    pour 300 tirages par graine, et les résultats sont regroupés dans un fichier CSV.
    
    A NOTER : Ce commentaire est volontairement long pour que le code soit lisible dans un éditeur de texte avec une largeur de 
    80 caractères. 
    Tsy asiana an'ity donc ilay version finale alefa any amin'i Mr Andry
"""

import random

from sacados.instance import charger
from sacados.tirage import choisir, probabilites_softmax, qualites

from .commun import ecrire_csv, mesurer_politique, total

NB_TIRAGES = 100_000
GRAINE_VERIF = 101


def verifier_tirage():
    """Question 6 (1re partie) : on tire NB_TIRAGES fois parmi A, B, C avec
    les densités brutes et T = 0,10, et on compare aux probabilités de la Q5."""
    cours = charger("cours_3")
    dens = qualites(cours["objets"], "densite")
    attendues = probabilites_softmax(dens, 0.10)

    print("Question 5 — cours_3, densités brutes, T = 0,10 :")
    cumul = 0
    for nom, q, p in zip(cours["noms"], dens, attendues):

        """Rappel : q for quality score and p for probability of selection expected"""

        cumul += p
        print(f"  {nom} : q = {q:.4f}  P = {p:.4f}  cumul = {cumul:.4f}")
    print(f"  somme = {sum(attendues):.6f}")

    rng = random.Random(GRAINE_VERIF)
    compte = [0, 0, 0]
    for _ in range(NB_TIRAGES):
        compte[choisir([0, 1, 2], rng, dens, 0.10)] += 1

    print(f"\nVérification sur {NB_TIRAGES} tirages (graine {GRAINE_VERIF}) :")
    lignes = []
    for i, nom in enumerate(cours["noms"]):
        f = compte[i] / NB_TIRAGES
        print(
            f"  {nom} : attendu {attendues[i]:.4f}  observé {f:.4f}  écart {f - attendues[i]:+.4f}")
        lignes.append({"objet": nom, "densite": round(dens[i], 6),
                       "temperature": 0.10,
                       "probabilite_attendue": round(attendues[i], 6),
                       "graine": GRAINE_VERIF,
                       "tirages": NB_TIRAGES, "effectif": compte[i],
                       "frequence_observee": round(f, 6)})
    ecrire_csv("partie2_verification_tirage.csv", lignes,
               ["objet", "densite", "temperature", "probabilite_attendue",
                "graine", "tirages", "effectif", "frequence_observee"])


def mesurer_qualite6():
    inst = charger("qualite_6")
    lignes = (mesurer_politique("partie2", inst, "uniforme", None, None)
              + mesurer_politique("partie2", inst, "glouton", "valeur", 0)
              + mesurer_politique("partie2", inst, "glouton", "densite", 0))
    print("\nMesures sur qualite_6 (scores normalisés, 3 graines x 300) :")
    for (pol, crit) in [("uniforme", ""), ("glouton", "valeur"), ("glouton", "densite")]:
        groupe = [l for l in lignes if l["politique"]
                  == pol and l["critere"] == crit]
        s, t, taux = total(groupe)
        print(f"  {pol:8} {crit:8} : {s}/{t} = {taux:.4f}")
    ecrire_csv("partie2_qualite6.csv", lignes)


def main():
    verifier_tirage()
    mesurer_qualite6()


if __name__ == "__main__":
    main()
