"""Partie 1, question 2 : la fonction valider."""


def valider(objets, K, V, indices):
    """Vérifie qu'une liste d'indices (les objets tels que x_i = 1) est un témoin.

    objets  : liste de couples (poids, valeur)
    K       : capacité du sac
    V       : valeur cible
    indices : liste des indices des objets emportés

    Renvoie un couple (ok, raison) :
      ok     = True si la décision est un témoin (poids <= K et valeur >= V)
      raison = texte expliquant le verdict.

    Ordre des vérifications : indices valides, puis absence de doublon,
    puis capacité, puis cible.
    """
    n = len(objets)

    # 1. Chaque indice doit être un entier entre 0 et n-1.
    for i in indices:
        if not isinstance(i, int) or isinstance(i, bool) or not 0 <= i < n:
            return False, f"indice invalide : {i!r}"

    # 2. Chaque objet est pris au plus une fois (x_i vaut 0 ou 1).
    if len(set(indices)) != len(indices):
        return False, "doublon : un objet est pris deux fois"

    poids = sum(objets[i][0] for i in indices)
    valeur = sum(objets[i][1] for i in indices)

    # 3. Contrainte de capacité.
    if poids > K:
        return False, f"capacité dépassée : poids {poids} > K = {K} ; valeur {valeur} < V = {V}"

    # 4. Contrainte de valeur.
    if valeur < V:
        return False, f"cible non atteinte : poids {poids} <= K = {K} ; valeur {valeur} < V = {V} "

    return True, f"témoin : poids {poids} <= {K} et valeur {valeur} >= {V}"
