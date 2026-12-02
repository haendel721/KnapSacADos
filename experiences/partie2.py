"""Partie 2 : vérification du tirage pondéré, puis mesures sur qualite_6.

1. Vérification du tirage (questions 5 et 6), sur cours_3 :
   densités brutes de A, B, C et T = 0,10. On tire NB_TIRAGES fois avec la
   graine GRAINE_VERIF et on compare les fréquences observées aux probabilités
   calculées par probabilites_softmax().
   -> resultats/partie2_verification_tirage.csv

2. Mesures sur qualite_6 (K = 10, V = 25 ; un objet (9, 19) et cinq (2, 5)),
   scores normalisés min-max, graines 101, 202, 303, 300 tentatives par graine :
   - uniforme ;
   - glouton par valeur : prend d'abord (9, 19), puis plus rien ne tient
     (9 + 2 > 10) : valeur 19 < 25, échec à chaque tentative ;
   - glouton par densité : 5/2 = 2,5 > 19/9 ≈ 2,11, il prend les cinq (2, 5)
     et atteint 25 : succès à chaque tentative.
   -> resultats/partie2_qualite6.csv

Lancer depuis la racine : python -m experiences.partie2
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
        # q : densité brute de l'objet ; p : probabilité attendue de le tirer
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
