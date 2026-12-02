"""Partie 2 : qualités des objets, normalisation et fonction de choix pour les objets à intégrer dans le sac.

Règle commune pour tous les modules: un seul tirage u = rng.random() par choix,
pour des résultats reproductibles avec une graine donnée.
"""
import math

# Tolérance pour comparer deux scores réels (ex. 5/3 calculé deux fois).
EPSILON = 1e-12

# ---------------------------------------------------------------------------
# Fonction Qualités
# ---------------------------------------------------------------------------


def qualites(objets, critere):
    """Renvoie la liste des qualités q_i des objets.

    critere = "valeur"  -> q_i = v_i
    critere = "densite" -> q_i = v_i / w_i
    w pour weight
    v pour value
    """
    if critere == "valeur":
        return [float(v) for (w, v) in objets]
    if critere == "densite":
        return [v / w for (w, v) in objets]
    raise ValueError(f"critère inconnu : {critere}")


def normaliser(qualite):
    """Normalisation min-max : ramène les scores dans l'intervalle [0, 1].
    Faite une seule fois par instance, sur tous les objets.
    Si tous les scores sont égaux, ils valent tous 1.
    """
    qualite_min, qualite_max = min(qualite), max(qualite)
    if qualite_max - qualite_min < EPSILON:
        return [1.0 for _ in qualite]
    return [(x - qualite_min) / (qualite_max - qualite_min) for x in qualite]


# ---------------------------------------------------------------------------
# Fonction des Probabilités softmax de choix
# ---------------------------------------------------------------------------

def probabilites_softmax(scores_candidats, T):
    """Softmax à la température T > 0 sur les scores des candidats.
    m   = max des scores
    a_i = exp((q_i - m) / T)      (soustraire m évite les débordements)
    P_i = a_i / somme des a_j
    """
    m = max(scores_candidats)
    a = [math.exp((q - m) / T) for q in scores_candidats]
    total = sum(a)
    return [x / total for x in a]


def tirer_selon(probas, u):
    """Renvoie la position du premier candidat dont le cumul dépasse strictement u.

    Si les arrondis empêchent tout dépassement (cumul final 0,9999999...),
    on renvoie le dernier candidat.
    """
    cumul = 0.0
    for k, p in enumerate(probas):
        cumul += p
        if cumul > u:
            return k
    return len(probas) - 1


def choisir(candidats, rng, scores=None, T=None):
    """Une fonction quihoisit un indice d'objet parmi `candidats` (liste non vide).

    - scores is None        : tirage UNIFORME parmi les candidats ;
    - T == 0                : GLOUTON, tirage uniforme parmi les candidats
                              de score maximal ;
    - T > 0                 : SOFTMAX à la température T.

    `scores` est la liste des scores des objets (indexée par
    l'indice de l'objet) ; seuls ceux des candidats sont utilisés.
    Un seul nombre u est tiré dans [0, 1[ par appel.
    """
    u = rng.random()

    if scores is None:
        pool = candidats
        k = min(int(u * len(pool)), len(pool) - 1)
        return pool[k]

    if T == 0:
        m = max(scores[j] for j in candidats)
        pool = [j for j in candidats if scores[j] >= m - EPSILON]
        k = min(int(u * len(pool)), len(pool) - 1)
        return pool[k]

    if T is None or T < 0:
        raise ValueError("T doit être 0 (glouton) ou strictement positif")

    probas = probabilites_softmax([scores[j] for j in candidats], T)
    return candidats[tirer_selon(probas, u)]
"""Partie 2 : qualités des objets, normalisation et fonction de choix pour les objets à intégrer dans le sac.

Règle commune pour tous les modules: un seul tirage u = rng.random() par choix,
pour des résultats reproductibles avec une graine donnée.
"""
import math

# Tolérance pour comparer deux scores réels (ex. 5/3 calculé deux fois).
EPSILON = 1e-12

# ---------------------------------------------------------------------------
# Fonction Qualités
# ---------------------------------------------------------------------------


def qualites(objets, critere):
    """Renvoie la liste des qualités q_i des objets.

    critere = "valeur"  -> q_i = v_i
    critere = "densite" -> q_i = v_i / w_i
    """
    if critere == "valeur":
        return [float(v) for (w, v) in objets]
    if critere == "densite":
        return [v / w for (w, v) in objets]
    raise ValueError(f"critère inconnu : {critere}")


def normaliser(qualite):
    """Normalisation min-max : ramène les scores dans [0, 1].

    Faite une seule fois par instance, sur tous les objets.
    Si tous les scores sont égaux, ils valent tous 1.
    """
    qualite_min, qualite_max = min(qualite), max(qualite)
    if qualite_max - qualite_min < EPSILON:
        return [1.0 for _ in qualite]
    return [(x - qualite_min) / (qualite_max - qualite_min) for x in qualite]


# ---------------------------------------------------------------------------
# Probabilités softmax de choix
# ---------------------------------------------------------------------------

def probabilites_softmax(scores_candidats, T):
    """Softmax à la température T > 0 sur les scores des candidats.
    m   = max des scores
    a_i = exp((q_i - m) / T)      (soustraire m évite les débordements)
    P_i = a_i / somme des a_j
    """
    m = max(scores_candidats)
    a = [math.exp((q - m) / T) for q in scores_candidats]
    total = sum(a)
    return [x / total for x in a]


def tirer_selon(probas, u):
    """Renvoie la position du premier candidat dont le cumul dépasse strictement u.

    Si les arrondis empêchent tout dépassement (cumul final 0,9999999...),
    on renvoie le dernier candidat.
    """
    cumul = 0.0
    for k, p in enumerate(probas):
        cumul += p
        if cumul > u:
            return k
    return len(probas) - 1


def choisir(candidats, rng, scores=None, T=None):
    """Choisit un indice d'objet parmi `candidats` (liste non vide).

    - scores is None        : tirage UNIFORME parmi les candidats ;
    - T == 0                : GLOUTON, tirage uniforme parmi les candidats
                              de score maximal ;
    - T > 0                 : SOFTMAX à la température T.

    `scores` est la liste des scores de TOUS les objets (indexée par
    l'indice de l'objet) ; seuls ceux des candidats sont utilisés.
    Un seul nombre u est tiré dans [0, 1[ par appel.
    """
    u = rng.random()

    if scores is None:
        pool = candidats
        k = min(int(u * len(pool)), len(pool) - 1)
        return pool[k]

    if T == 0:
        m = max(scores[j] for j in candidats)
        pool = [j for j in candidats if scores[j] >= m - EPSILON]
        k = min(int(u * len(pool)), len(pool) - 1)
        return pool[k]

    if T is None or T < 0:
        raise ValueError("T doit être 0 (glouton) ou strictement positif")

    probas = probabilites_softmax([scores[j] for j in candidats], T)
    return candidats[tirer_selon(probas, u)]
