"""Partie 1, question 3 : une tentative, puis le solveur à budget."""

import random

from .tirage import choisir
from .validation import valider


def candidats_admissibles(objets, K, pris, poids_courant):
    """Ensemble F : objets non pris (x_j = 0) qui tiennent encore
    (w_j + poids courant <= K), dans l'ordre des indices."""
    return [j for j, (w, v) in enumerate(objets)
            if not pris[j] and w + poids_courant <= K]


def tentative(objets, K, V, rng, scores=None, T=None):
    """Une tentative : on part du sac vide et on ajoute un objet à la fois.

    À chaque étape :
      1. si la valeur courante atteint la valeur V, on renvoie le témoin validé ;
      2. sinon on liste les candidats admissibles ; s'il n'y en a plus, échec ;
      3. sinon on tire un seul (uniforme, glouton ou softmax) et on l'ajoute.

    Renvoie la liste des indices du témoin, ou None si aucun témoin.
    """
    pris = [False] * len(objets)      # le vecteur x
    choisis = []                      # les indices i tels que x_i = 1
    poids = 0 
    valeur = 0

    while True:
        if valeur >= V:
            ok, raison = valider(objets, K, V, choisis)
            assert ok, raison  # garde-fou : ne doit jamais échouer
            return choisis
        F = candidats_admissibles(objets, K, pris, poids)
        if not F:
            return None
        j = choisir(F, rng, scores, T)
        pris[j] = True
        choisis.append(j)
        poids += objets[j][0]
        valeur += objets[j][1]


def solveur_budget(objets, K, V, rng, budget, scores=None, T=None):
    """Enchaîne au plus `budget` tentatives et s'arrête au premier témoin.

    Renvoie (reponse, temoin, tentatives_utilisees) avec
    reponse = "OUI" si un témoin est trouvé, "INCONNU" sinon.
    """
    for t in range(1, budget + 1):
        temoin = tentative(objets, K, V, rng, scores, T)
        if temoin is not None:
            return "OUI", temoin, t
    return "INCONNU", None, budget


def mesurer(objets, K, V, graine, nb_tentatives, scores=None, T=None):
    """Lance `nb_tentatives` tentatives indépendantes avec un générateur
    initialisé par `graine`, et renvoie le nombre de succès."""
    rng = random.Random(graine)
    return sum(tentative(objets, K, V, rng, scores, T) is not None
               for _ in range(nb_tentatives))
