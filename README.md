# Sac à dos 0–1 — compte rendu

**Groupe :** Haendel-Sylla (2 étudiants) · **Mention et niveau :** IGGLIA M1

| Membre (NOM, prénom) | Adresse Mail | Compte GitHub |
|---|---|---|
| RAINIMAMORISOA Abraham Haendel | bramwalker2@gmail.com | @haendel721 |
| RAKOTOZAFY Sombiniana Sylla | niainasombi345@gmail.com | @sosom714 |

| | |
|---|---|
| **Dépôt** | https://github.com/haendel721/KnapSacADos |
| **Adresse renseignée dans le [formulaire de rendu](https://docs.google.com/forms/d/e/1FAIpQLSfdw0EA7a1sWar1eDTjVG7BGPA1To9a1hycb2p0MtQXJVK3vQ/viewform)** | Oui |
| **Date du dernier commit** | 3 décembre 2026 |

Sujet : [github.com/AndryRAB/algo-m1-knapsack-softmax](https://github.com/AndryRAB/algo-m1-knapsack-softmax) · ISPM — [www.ispm-edu.com](https://www.ispm-edu.com)

---

## 0. Reproduire nos résultats

| | |
|---|---|
| **Langage et version** | Python 3.10 (environnement virtuel créé avec `py -3.10`, testé avec Python 3.10.10). Les expériences autres que la courbe redonnent aussi des CSV identiques avec Python 3.14.4. |
| **Bibliothèques utilisées** (et pourquoi) | Bibliothèque standard uniquement pour le solveur et les expériences (`random`, `math`, `json`, `csv`). `matplotlib` sert seulement à tracer la courbe (`requirements.txt`). Les tests utilisent `unittest` (standard). |
| **Générateur pseudo-aléatoire** | `random.Random(graine)` de Python (Mersenne Twister). Un générateur neuf est créé pour chaque couple (réglage, graine). Chaque choix d'objet consomme exactement un nombre `u = rng.random()` dans [0, 1[. |
| **Graines** | 101, 202, 303 (et 101 pour la vérification du tirage pondéré) |
| **Tentatives par graine et par réglage** | 300 (soit 900 par réglage) ; budget du solveur : 300 tentatives |

Installation, depuis la racine du dépôt (Windows, PowerShell) :

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Commandes pour relancer chaque expérience, toujours depuis la racine du dépôt :

```powershell
.\.venv\Scripts\python.exe -m unittest -v                     # 11 tests unitaires
.\.venv\Scripts\python.exe -m experiences.partie1             # Q1, premier contrôle, solveur à budget
.\.venv\Scripts\python.exe -m experiences.partie2             # Q5, vérification du tirage, qualite_6
.\.venv\Scripts\python.exe -m experiences.partie3             # Q7, balayage de T sur compromis_10
.\.venv\Scripts\python.exe -m experiences.courbe              # Q8, figure (lit le CSV de la partie 3)
.\.venv\Scripts\python.exe -m experiences.approfondissement   # approfondissement
.\.venv\Scripts\python.exe -m experiences.tout                # tout, dans l'ordre (≈ 10 s)
```

Chaque script réécrit ses CSV dans `resultats/` ; `courbe` réécrit `figures/taux_vs_temperature.png`. Comme toutes les mesures sont pilotées par les graines, une nouvelle exécution redonne exactement les mêmes fichiers.

Organisation du dépôt :

```
sacados/instance.py               chargement des JSON
sacados/validation.py             valider (Q2)
sacados/tirage.py                 qualites, normaliser, softmax, choisir (Q2, Q4)
sacados/solveur.py                tentative, solveur_budget, mesurer (Q3)
experiences/commun.py             protocole (graines, 300 tentatives) et écriture CSV
experiences/partie1.py            expériences de la partie 1
experiences/partie2.py            expériences de la partie 2
experiences/partie3.py            expériences de la partie 3 + probabilité théorique
experiences/courbe.py             figure de la question 8
experiences/approfondissement.py  approfondissement
experiences/tout.py               relance toutes les expériences
tests/tests_sacados.py            tests unitaires (11 tests)
instances/                        les 10 instances du sujet
resultats/                        CSV des mesures
figures/                          courbe
requirements.txt                  dépendance (matplotlib)
```

Format de nos fichiers CSV de mesures (`partie1_cours3.csv`, `partie2_qualite6.csv`, `partie3_compromis10.csv`, `approfondissement.csv`), une ligne par réglage et par graine :

| Colonne | Sens |
|---|---|
| `experience` | partie1, partie2, partie3 ou approfondissement |
| `instance` | nom de l'instance |
| `politique` | `uniforme`, `glouton` (T = 0) ou `softmax` (T > 0) |
| `critere` | qualité utilisée : `valeur` ou `densite` (normalisée min-max) ; vide pour l'uniforme |
| `temperature` | T (0 pour le glouton, vide pour l'uniforme) |
| `fraction_optimum` | (approfondissement seulement) 0,7, 0,9 ou 1 |
| `cible` | V utilisé |
| `graine` | graine du générateur |
| `tentatives` | nombre de tentatives (300) |
| `succes` | nombre de tentatives ayant produit un témoin |
| `taux` | `succes / tentatives` (arrondi, recalculable) |

Le taux d'un réglage = somme des `succes` de ses trois lignes / somme des `tentatives`.

Deux fichiers annexes :
- `partie1_solveur_budget.csv` : réponse du solveur par instance et graine (budget, réponse, tentatives utilisées, témoin) ;
- `partie2_verification_tirage.csv` : vérification du tirage pondéré (objet, densité, température, probabilité attendue, graine, nombre de tirages, effectif, fréquence observée).

---

## 1. Partie 1 — valider et construire une tentative uniforme

### Question 1 — à la main, sur `cours_3` (K = 6, V = 10)

| Décision x | Ensemble | Poids emporté Σ wᵢxᵢ | Valeur emportée Σ vᵢxᵢ | Verdict du validateur (et raison) |
|---|---|---|---|---|
| (1, 1, 0) | {A, B} | 4 + 3 = 7 | 7 + 5 = 12 | Rejet : capacité dépassée (7 > 6), même si la valeur suffit |
| (1, 0, 0) | {A} | 4 | 7 | Rejet : cible non atteinte (7 < 10) |
| (0, 1, 1) | {B, C} | 3 + 3 = 6 | 5 + 5 = 10 | **Témoin** : 6 ≤ 6 et 10 ≥ 10 |

Ces valeurs correspondent aux verdicts affichés par `python -m experiences.partie1`.

**Prédiction** de la probabilité de succès d'une tentative uniforme, avec le raisonnement :

Au premier tirage, les trois objets tiennent : chacun a la probabilité 1/3.
- Si A sort (1/3) : poids 4, il reste 2 de place, plus aucun objet ne tient. La tentative s'arrête avec la valeur 7 < 10 : **échec**.
- Si B sort (1/3) : poids 3. A ne tient plus (3 + 4 = 7 > 6), seul C tient : il est tiré avec la probabilité 1. On obtient {B, C} : **succès**.
- Si C sort (1/3) : par symétrie, **succès**.

Probabilité de succès prédite : **P = 2/3 ≈ 0,667**.

### Questions 2 et 3 — nos choix d'implémentation

- **Représentation.** Les objets forment une liste de tuples `(poids, valeur)` ; l'objet *i* est `objets[i]`. Une décision *x* est stockée de deux façons dans la tentative : un tableau de booléens `pris` (le vecteur *x*) pour tester vite si un objet est déjà pris, et la liste `choisis` des indices tels que *x*ᵢ = 1. Un témoin est cette liste d'indices, renvoyée seulement après validation.
- **`valider(objets, K, V, indices)`** (`sacados/validation.py`) renvoie `(ok, raison)`. Les quatre contrôles se font dans cet ordre :
  1. **indices valides** : chaque indice est un entier (booléens exclus) compris entre 0 et n − 1 ;
  2. **aucun doublon** : `len(set(indices)) == len(indices)`, donc chaque objet est pris au plus une fois ;
  3. **capacité** : poids total ≤ K ;
  4. **cible** : valeur totale ≥ V.

  Les deux premiers contrôles écartent une décision mal formée avant tout calcul. Le message de raison décrit le premier contrôle qui échoue (par exemple `capacité dépassée : poids 7 > K = 6` pour {A, B}).
- **Tentative (`sacados/solveur.py`).** On part du sac vide. À chaque tour : (a) si la valeur courante ≥ V, on valide et on renvoie le témoin ; (b) sinon on construit `F = [j for j … if not pris[j] and w_j + poids_courant <= K]`, dans l'ordre croissant des indices ; (c) si `F` est vide, on renvoie `None` ; (d) sinon `choisir` tire **un seul** objet de `F`, qu'on ajoute. Une nouvelle tentative repart toujours d'un sac vide.
- **`choisir(candidats, rng, scores=None, T=None)`** : sans scores, tirage uniforme `candidats[int(u·len)]`. Les cas T = 0 et T > 0 sont décrits à la question 4.

### Premier contrôle

Données brutes : `resultats/partie1_cours3.csv`.

| Instance | Graine | Tentatives | Succès | Taux |
|---|---|---|---|---|
| `cours_3` | 101 | 300 | 188 | 0,627 |
| `cours_3` | 202 | 300 | 206 | 0,687 |
| `cours_3` | 303 | 300 | 208 | 0,693 |
| **Total** | | 900 | 602 | **0,669** |

Écart entre notre prédiction et notre mesure, et explication :

Mesure 0,669 contre une prédiction de 0,667 : l'écart est de +0,002. Chaque tentative est une épreuve de Bernoulli de paramètre p = 2/3. Sur 900 tentatives, l'écart-type du taux mesuré vaut √(p(1−p)/900) ≈ 0,016, et l'écart observé en est bien inférieur. Par graine (300 tentatives), l'écart-type vaut ≈ 0,027 : la graine 101 (0,627) s'écarte de −1,5 écart-type, ce qui reste une fluctuation d'échantillonnage normale. La mesure confirme la prédiction.

Notre solveur à budget sur `cours_3` et sur `impossible_3` (`resultats/partie1_solveur_budget.csv`) :

| Instance | V | Graine | Budget | Réponse | Tentatives utilisées | Témoin |
|---|---|---|---|---|---|---|
| `cours_3` | 10 | 101 | 300 | OUI | 1 | {B, C} |
| `cours_3` | 10 | 202 | 300 | OUI | 1 | {B, C} |
| `cours_3` | 10 | 303 | 300 | OUI | 2 | {B, C} |
| `impossible_3` | 11 | 101 | 300 | INCONNU | 300 | — |
| `impossible_3` | 11 | 202 | 300 | INCONNU | 300 | — |
| `impossible_3` | 11 | 303 | 300 | INCONNU | 300 | — |

**Pourquoi le solveur renvoie-t-il `INCONNU` quand toutes les tentatives échouent ? Que peut-on conclure, et que ne peut-on pas conclure ?**

Le solveur est une méthode **de recherche aléatoire, incomplète**. Un succès fournit une preuve : le témoin, que l'on vérifie avec `valider`, donc la réponse OUI est certaine. Un échec ne prouve rien : les tentatives n'explorent qu'une partie des 2ⁿ décisions, et un témoin pourrait exister sans avoir été tiré. Répondre NON serait donc une affirmation non justifiée. INCONNU est la seule réponse honnête.

Sur `impossible_3`, la réponse est réellement NON : la valeur maximale sans dépasser K = 6 est 10 (l'optimum fourni), et 10 < 11. Mais **ce n'est pas le solveur qui le prouve** : le prouver demande une méthode exacte (énumérer les 8 sous-ensembles, ou programmation dynamique). Ce qu'on peut conclure d'un INCONNU après 300 échecs, c'est seulement que, si un témoin existe, la probabilité p qu'une tentative le trouve est probablement petite : avec la « règle de trois », p < 3/300 = 1 % au niveau de confiance d'environ 95 %.

---

## 2. Partie 2 — du score au tirage

### `qualite_6` : prévision AVANT exécution

Objets : un gros (9, 19), de densité 19/9 ≈ 2,11, et cinq petits (2, 5), de densité 2,5. K = 10, V = 25.

- **Premier choix du glouton par valeur : le gros objet (9, 19)**, car 19 > 5. **Conséquence :** il reste 1 de place, plus aucun petit objet (poids 2) ne tient. Le sac s'arrête à la valeur 19 < 25 : échec à **chaque** tentative (taux prévu 0 %).
- **Premier choix du glouton par densité : un petit objet (2, 5)**, car 2,5 > 2,11. Les cinq petits sont ex aequo, on en tire un au hasard. **Conséquence :** dès le premier petit objet pris, le gros ne tient plus (2 + 9 = 11 > 10). Le glouton prend donc les cinq petits : poids 10, valeur 25 = V, succès à **chaque** tentative (taux prévu 100 %).
- Uniforme (pour comparaison) : on échoue seulement si le gros sort au premier tirage (1/6). Sinon, le même raisonnement mène aux cinq petits. Taux prévu : **5/6 ≈ 0,833**.

### Question 4 — notre tirage pondéré

Dans `sacados/tirage.py`, `choisir` tire **un seul** `u = rng.random()` dans [0, 1[ à chaque appel, quel que soit le mode.

- **T = 0 (glouton)** : on calcule m = max des scores des candidats, on garde ceux dont le score vaut m (à 10⁻¹² près, pour les réels calculés de deux manières), puis on tire uniformément parmi eux avec `int(u·taille)`.
- **T > 0 (softmax)** : on calcule m = maxⱼ∈F qⱼ, aᵢ = exp((qᵢ − m)/T), puis Pᵢ = aᵢ / Σⱼ aⱼ. Soustraire m garantit aᵢ ≤ 1 et évite les débordements de `exp` quand T est petit. Le meilleur candidat a toujours aᵢ = 1.
- **Cumul (`tirer_selon`)** : on parcourt les candidats dans l'ordre de F (indices croissants), on ajoute Pᵢ à un cumul, et on renvoie le premier candidat dont le cumul **dépasse strictement** u.
- **Arrondis** : à cause des flottants, le cumul final peut valoir 0,99999999 au lieu de 1. Si u est encore plus grand, aucun cumul ne le dépasse : la boucle se termine alors sans retour, et on renvoie **le dernier candidat**. Un test unitaire (`test_arrondi`) vérifie ce cas.
- Les scores sont normalisés min-max **une fois par instance** (`normaliser`), sur tous les objets, avant les tentatives. Si tous les scores sont égaux, ils valent tous 1.

### Question 5 — calcul à la main (`cours_3`, densités brutes, T = 0,10)

m = 1,75 (densité de A).

| Objet | Densité qᵢ | aᵢ = exp((qᵢ − m)/T) | Pᵢ = aᵢ / Σa | Cumul |
|---|---|---|---|---|
| A | 7/4 = 1,7500 | exp(0) = 1 | 1 / 1,8692 = 0,5350 | 0,5350 |
| B | 5/3 ≈ 1,6667 | exp(−0,8333) = 0,4346 | 0,2325 | 0,7675 |
| C | 5/3 ≈ 1,6667 | 0,4346 | 0,2325 | 1,0000 |

Σa = 1,8692. Somme des probabilités : 0,5350 + 0,2325 + 0,2325 = **1**. Objet tiré pour u = 0,60 : le cumul de A (0,5350) ne dépasse pas 0,60, celui de B (0,7675) le dépasse : **B**.

### Question 6 — vérification et mesures

**Vérification du tirage pondéré sur une liste fixe.** Dans `experiences/partie2.py`, on appelle **100 000 fois** `choisir` sur la liste fixe [A, B, C], avec les densités brutes de `cours_3`, T = 0,10 et un générateur initialisé par la graine 101. On compte combien de fois chaque objet sort, puis on compare ces fréquences aux probabilités de la question 5, calculées par `probabilites_softmax`. Données brutes : `resultats/partie2_verification_tirage.csv`.

| Objet | Probabilité attendue | Effectif observé (sur 100 000) | Fréquence observée | Écart |
|---|---|---|---|---|
| A | 0,5350 | 53 225 | 0,5323 | −0,0027 |
| B | 0,2325 | 23 490 | 0,2349 | +0,0024 |
| C | 0,2325 | 23 285 | 0,2329 | +0,0003 |

L'écart-type d'une fréquence sur 100 000 tirages vaut √(p(1−p)/100 000), soit 0,0016 pour A et 0,0013 pour B et C. Chaque écart observé reste inférieur à 2 écarts-types : les fréquences sont compatibles avec les probabilités attendues, ce qui est compatible avec un tirage pondéré correct.

**Mesures sur `qualite_6`** (scores normalisés ; graines 101/202/303, 300 tentatives chacune ; `resultats/partie2_qualite6.csv`) :

| Politique | Succès / tentatives | Taux |
|---|---|---|
| Uniforme | 755 / 900 | 0,839 |
| Glouton par valeur | 0 / 900 | 0,000 |
| Glouton par densité | 900 / 900 | 1,000 |

Les gloutons se sont-ils comportés comme prévu ? Comparaison des deux qualités :

Oui, exactement : 0 % pour le glouton par valeur et 100 % pour le glouton par densité, sur chacune des trois graines. L'uniforme mesure 0,839 contre 0,833 prévu (écart-type ≈ 0,012 sur 900 tentatives). Sur `qualite_6`, chaque glouton réussit soit toujours, soit jamais : ses seuls ex aequo sont les cinq petits objets, identiques, donc le départage aléatoire ne change pas le résultat. Ce n'est pas vrai en général : avec des ex aequo différents, deux tentatives gloutonnes peuvent aboutir à des sacs différents.

La **valeur** seule est trompeuse, car elle ignore la place consommée : le gros objet rapporte le plus mais occupe 9 des 10 unités. La **densité** mesure la valeur par unité de capacité, ce qui est la bonne quantité quand la capacité est la ressource rare. C'est elle qu'on retient pour la partie 3.

---

## 3. Partie 3 — trouver un réglage et le justifier

Avant de mesurer, sur `compromis_10` : que se passe-t-il si le tirage favorise presque toujours le plus grand score ? Et si les dix objets sont presque équiprobables ?

Densités normalisées : A = 1 (1,75 brut), B = C = 0,941 (1,667 brut), D1…D7 = 0 (0,333 brut). Le **seul** témoin est {B, C}.

- **Tirage qui favorise presque toujours le plus grand score (T → 0)** : on prend A en premier. A pèse 4, il reste 2 de place, rien ne tient plus et la valeur reste à 7. C'est un **échec quasi systématique** : le glouton est piégé par son premier choix.
- **Objets presque équiprobables (T grand, ou uniforme)** : il faut tirer B ou C en premier (2 chances sur 10), puis l'autre parmi les 8 objets qui tiennent encore (C et D1…D7, A ne tient plus) : 1 chance sur 8. Les 7 objets inutiles « noient » le bon choix : P = 2/10 × 1/8 = **2,5 %**.

Il faut donc une température intermédiaire : assez chaude pour ne pas toujours prendre A, assez froide pour bien choisir au deuxième tirage.

### Question 7 — mesures (graines 101, 202, 303 ; 300 tentatives par graine)

Densités normalisées ; données brutes dans `resultats/partie3_compromis10.csv`, une ligne par réglage et par graine. La colonne « théorie » est la probabilité exacte calculée par `taux_theorique` (voir la question 8), donnée pour contrôle.

| Réglage | Succès / tentatives (total des 3 graines) | Taux | Théorie |
|---|---|---|---|
| Uniforme | 20 / 900 | 0,022 | 0,025 |
| Glouton par densité (T = 0) | 0 / 900 | 0,000 | 0,000 |
| T = 0,05 | 341 / 900 | 0,379 | 0,382 |
| T = 0,15 | 503 / 900 | **0,559** | 0,565 |
| T = 0,30 | 390 / 900 | 0,433 | 0,436 |
| T = 0,70 | 121 / 900 | 0,134 | 0,144 |
| T = 2 | 42 / 900 | 0,047 | 0,050 |

### Question 8 — courbe et analyse

![Taux de succès en fonction de T](figures/taux_vs_temperature.png)

Points pâles : taux par graine. Points reliés : total des 3 graines. Carré rouge : glouton (T = 0). Tirets verts : référence uniforme. Pointillés gris : probabilité exacte.

**Meilleur réglage essayé : softmax à T = 0,15, avec 503/900 = 55,9 % de succès**, soit 25 fois l'uniforme (2,2 %), alors que le glouton est à 0 %.

**Explication de sa position** (rôle du premier choix, objets encore admissibles au deuxième tirage) :

Une tentative réussit si et seulement si : (1) **le premier choix** est B ou C, et non A ; (2) **au deuxième tirage**, parmi les objets encore admissibles, C (ou B) et les sept D, on choisit le bon objet. A n'est plus admissible, car 3 + 4 > 6. Le taux de succès est le produit des deux probabilités :

| T | P(A en 1er) | P(B ou C en 1er) | P(bon 2e choix) | Produit |
|---|---|---|---|---|
| 0,05 | 0,619 | 0,381 | 1,000 | 0,382 |
| **0,15** | 0,424 | 0,573 | 0,987 | **0,565** |
| 0,30 | 0,346 | 0,568 | 0,767 | 0,436 |
| 0,70 | 0,221 | 0,407 | 0,354 | 0,144 |
| 2 | 0,139 | 0,270 | 0,186 | 0,050 |

- **Premier choix** : A (score 1) et B, C (0,941) ont des scores **très proches** (écart 0,059). Dès que T est de l'ordre de cet écart, le softmax ne privilégie plus beaucoup A : à T = 0,15, B ou C sortent déjà 57 % du temps. À T = 0,05, A domine encore (62 %).
- **Deuxième choix** : l'écart entre C (0,941) et les D (0) est **grand**. Tant que T reste nettement inférieur à 0,941, C est presque toujours choisi : 98,7 % à T = 0,15. Quand T grandit, les sept D finissent par l'emporter par leur nombre : 35 % de bon choix seulement à T = 0,70.
- **T = 0,15** est donc le meilleur compromis essayé : il est assez chaud pour « casser » le piège du premier choix, et assez froid pour ne pas se laisser noyer au deuxième tirage. La courbe théorique, maximale autour de T ≈ 0,16, confirme que ce point est proche de l'optimum réel. Les mesures suivent la théorie à moins de 0,01 près.

---

## 4. Approfondissement (facultatif)

Tableau de référence : `resultats/approfondissement.csv` (`python -m experiences.approfondissement`). Cible = ⌈fraction × optimum⌉. Densités normalisées ; 3 graines × 300 tentatives, soit 900 tentatives par case.

| Instance | Fraction | Cible | Uniforme | Glouton densité | Softmax T = 0,15 |
|---|---|---|---|---|---|
| independante_12 | 70 % | 86 | 54,3 % | 100 % | 80,9 % |
| independante_12 | 90 % | 110 | 6,3 % | 100 % | 16,3 % |
| independante_12 | 100 % | 122 | 2,0 % | 100 % | 4,0 % |
| independante_24 | 70 % | 211 | 35,9 % | 100 % | 98,6 % |
| independante_24 | 90 % | 271 | 0,0 % | 100 % | 13,2 % |
| independante_24 | 100 % | 301 | 0,0 % | 100 % | 0,0 % |
| independante_48 | 70 % | 410 | 44,8 % | 100 % | 97,6 % |
| independante_48 | 90 % | 527 | 0,0 % | 100 % | 3,4 % |
| independante_48 | 100 % | 585 | 0,0 % | 0,0 % | 0,0 % |
| correlee_12 | 70 % | 124 | 100 % | 100 % | 100 % |
| correlee_12 | 90 % | 159 | 53,6 % | 100 % | 59,7 % |
| correlee_12 | 100 % | 176 | 0,9 % | 0,0 % | 2,0 % |
| correlee_24 | 70 % | 257 | 100 % | 100 % | 100 % |
| correlee_24 | 90 % | 330 | 76,3 % | 100 % | 100 % |
| correlee_24 | 100 % | 366 | 0,1 % | 0,0 % | 5,7 % |
| correlee_48 | 70 % | 514 | 100 % | 100 % | 100 % |
| correlee_48 | 90 % | 661 | 70,3 % | 100 % | 99,0 % |
| correlee_48 | 100 % | 734 | 0,0 % | 0,0 % | 0,0 % |

1. **Deux cibles sur la même instance** (`independante_24`) : en passant de 70 % à 90 % de l'optimum, l'uniforme chute de 35,9 % à 0 %, et le softmax de 98,6 % à 13,2 %. Une cible plus exigeante réduit énormément le nombre de témoins : les tentatives peu guidées ne les trouvent presque plus, alors que le guidage par la densité en trouve encore. À 100 % de l'optimum, le softmax tombe lui aussi à 0/900, alors que le glouton par densité réussit à chaque tentative.
2. **Les trois tailles à fraction d'optimum fixée** (90 %) : dans la famille indépendante, l'uniforme passe de 6,3 % (n = 12) à 0 % (n = 24 et 48), et le softmax de 16,3 % à 13,2 % puis 3,4 %. Dans la famille corrélée, l'uniforme passe de 53,6 % à 76,3 % puis 70,3 %, et le softmax de 59,7 % à 100 % puis 99,0 %.
3. **Comparaison des deux familles.** Dans la famille corrélée (v = w + 10), la densité vaut 1 + 10/w : elle va d'environ 1,33 (w = 30) à 11 (w = 1) et favorise les objets légers. La valeur d'un sac vaut son poids plus 10 par objet : tout sac bien rempli a donc une valeur élevée. 70 % de l'optimum est atteint à chaque tentative par les trois stratégies, et 90 % très souvent. L'optimum exact, en revanche, demande de remplir exactement la capacité avec la bonne combinaison (sur les trois instances corrélées, le sac optimal pèse exactement K). Le glouton échoue alors (0 %) : il prend d'abord les objets légers et ne tombe pas sur la combinaison exacte. La normalisation min-max joue aussi un rôle : dans `correlee_12`, un objet de poids 1 a une densité de 11, loin des autres, si bien que 11 scores normalisés sur 12 sont ≤ 0,22. Le softmax à T = 0,15 y distingue mal les objets restants et se rapproche de l'uniforme (59,7 % contre 53,6 % à 90 %), alors que dans `correlee_24` (densité maximale 2,67, scores étalés) il atteint 100 %. Dans la famille indépendante, poids et valeurs ne sont pas liés : il y a de très bons et de très mauvais objets, un tirage peu guidé est pénalisé, et le glouton par densité atteint même l'optimum exact pour n = 12 et 24 (mais pas pour n = 48).
4. **Effet de la taille, conclusion.** Nous n'avons qu'une instance par taille et par famille : on ne peut pas séparer l'effet de n de celui de l'instance elle-même. Avec cette réserve, l'effet de la taille **dépend de la famille et de la cible** :
   - famille indépendante, à 90 % : les taux baissent quand n grandit (uniforme 6,3 % → 0 % → 0 % ; softmax 16,3 % → 13,2 % → 3,4 %). À 70 %, en revanche, il n'y a pas de tendance nette (softmax 80,9 % → 98,6 % → 97,6 % ; uniforme 54,3 % → 35,9 % → 44,8 %) ;
   - famille corrélée, à 90 % : les taux se maintiennent ou augmentent (uniforme 53,6 % → 76,3 % → 70,3 % ; softmax 59,7 % → 100 % → 99,0 %) ;
   - le glouton atteint 100 % à 70 % et 90 % de l'optimum sur les six instances. À 100 %, il réussit sur `independante_12` et `independante_24` et échoue sur les quatre autres. Sur `correlee_12` et `correlee_24`, seuls les tirages avec du hasard gardent alors une petite chance : uniforme 0,9 % et 0,1 %, softmax 2,0 % et 5,7 %.
5. **Comment interpréter un taux mesuré de 0 %.** Ce n'est **pas** une preuve d'impossibilité : ici, toutes les cibles sont ≤ optimum, donc un témoin existe toujours. Cela signifie seulement que la probabilité p de succès d'une tentative est trop petite pour être observée avec 900 tentatives. Par la règle de trois, p < 3/900 ≈ 0,33 % (confiance ≈ 95 %). Pour le glouton, 0 % veut dire que ses trajectoires, qui ne dépendent que du départage des ex aequo, ne mènent jamais au témoin. C'est la version expérimentale du « INCONNU » de la partie 1.

---

## 5. Lien avec l'IA

La fonction de tirage (softmax à température sur des scores, puis un seul tirage u parcourant les probabilités cumulées) est exactement celle qu'utilise un modèle de langage pour choisir le prochain token : T = 0 donne le décodage glouton (« greedy »), un T élevé un texte plus varié mais moins cohérent. Les scores ne seraient plus des densités mais les **logits** produits par le réseau de neurones pour chaque token du vocabulaire, calculés à partir du contexte déjà écrit, et l'ensemble F des candidats admissibles correspondrait à un filtrage du vocabulaire (top-k, top-p).

---

## 6. Conclusion

**Aucune stratégie n'est la meilleure partout ; le bon réglage dépend de la structure de l'instance, et nos mesures le montrent :**

- Quand la densité est un **guide fiable**, le **glouton par densité** est imbattable : 900/900 sur `qualite_6` (uniforme 83,9 %, glouton par valeur 0 %), et 100 % à 70 % et 90 % de l'optimum sur les 6 instances de l'approfondissement.
- Quand le meilleur premier choix est un **piège** (`compromis_10`), le glouton tombe à **0 %** et l'uniforme à **2,2 %**. Le **softmax à T = 0,15** atteint **55,9 %** (503/900), car il garde un peu de hasard sur les objets presque aussi bons, tout en écartant les objets clairement mauvais.
- La température doit être **calibrée par rapport aux écarts de scores** : assez grande pour départager des objets proches (écart 0,06), et assez petite devant les écarts avec les mauvais objets (écart 0,94). Trop froid (T = 0,05 : 37,9 %) ou trop chaud (T = 2 : 4,7 %), on perd.
- Pour une cible **exacte** sur les plus grandes instances (`independante_48` et `correlee_48` à 100 % de l'optimum), les trois stratégies mesurent 0 %. Le solveur répond alors INCONNU, ce qui ne permet pas de conclure à l'impossibilité.

---

## 7. Transparence sur l'usage de l'IA

> Les outils d'IA sont **autorisés**, à condition d'être **déclarés ici en totalité**. Un usage non déclaré est sanctionné. Une déclaration honnête n'est jamais pénalisée en elle-même. Chaque membre doit pouvoir expliquer à l'oral tout le code rendu, y compris celui produit avec une IA.

Cochez une case :

- [ ] Aucun membre du groupe n'a utilisé d'outil d'IA pour ce hackathon.
- [x] Un ou plusieurs membres ont utilisé des outils d'IA, détaillés ci-dessous.

### Outils utilisés

Nous avons utilisé deux outils d'IA : **Claude (Anthropic)**, sur un même compte partagé par les deux membres, et **ChatGPT (OpenAI)**, utilisé par Haendel pour des corrections.

| Membre | Outil (nom, version ou modèle) | Usage (comprendre, concevoir, coder, déboguer, rédiger, traduire…) | Parties concernées (fichiers, fonctions, questions) |
|---|---|---|---|
| Haendel et Sylla | Claude (Anthropic), conversation de départ | Comprendre le sujet, auditer le dépôt du sujet, planifier le travail, concevoir l'architecture, coder, expliquer le code, rédiger une première version du compte rendu | Tout le dépôt : `sacados/`, `experiences/`, `tests/`, calculs des questions 1 et 5, analyse de la partie 3 et de l'approfondissement, ce `README.md` |
| Sylla | Claude Code (extension VS Code), modèle Claude Opus 5.5 | Revue critique du projet, vérification des résultats et des calculs, débogage (installation de matplotlib), aide Git (branches, conflits, fusions), corrections, rédaction du README final | `sacados/tirage.py`, `sacados/validation.py`, `sacados/solveur.py`, `experiences/approfondissement.py`, dépôt Git, ce `README.md` |
| Haendel | Claude Code (extension VS Code) | Même type d'usage que Sylla, sur son poste | Sa branche `haendel` |
| Haendel | ChatGPT (OpenAI) | Corrections | Sa branche `haendel` |

 Certaines opérations Git (commits, fusions, résolution de conflits, poussées) ont été exécutées par Claude Code depuis le poste de Sylla, à sa demande explicite.

### Principales invites (prompts)

1. **Haendel et Sylla** — invite de départ, construite ensemble avec le cadre ACTIF-VE (voir la section 9) :

   > Bonsoir Claude,
   >
   > J'aurai besoin de ton aide pour travailler sur un projet universitaire réalisé dans le cadre de la matière **Algorithmique Avancée**. Pour commencer, je veux que tu analyses le projet, comprennes le sujet et m'accompagnes dans sa réalisation, sans encore rédiger le README final.
   >
   > **A — Action** : Analyse le dépôt GitHub, le sujet et les éléments disponibles afin de comprendre précisément le travail demandé et l'état actuel du projet. Identifie les étapes nécessaires pour mener correctement le projet jusqu'à sa finalisation.
   >
   > **C — Contexte** : Le projet concerne un problème de **sac à dos (Knapsack)** et différentes stratégies de résolution, notamment le tirage uniforme, les stratégies gloutonnes et le **softmax avec température**. Dépôt GitHub : https://github.com/AndryRAB/algo-m1-knapsack-softmax — Support de cours disponible ici : https://drive.google.com/drive/folders/1t_lAOfVkEOFe5OGfr0-IZA7MmtIxSck9
   >
   > **T — Ton** : Adopte un ton de **binôme technique** : direct, pédagogique et critique lorsque c'est nécessaire. Explique tes choix et signale clairement les points qui nécessitent une vérification ou une décision de ma part.
   >
   > **I — Input** : Base-toi en priorité sur le dépôt, le sujet et les supports fournis. Si une information manque ou si tu dois accéder au support de cours ou à un autre document pour vérifier quelque chose, demande-le-moi plutôt que de supposer.
   >
   > **F — Forme** : Commence par un **audit synthétique de l'existant** : ce que tu comprends du sujet, ce qui est déjà réalisé, ce qui semble manquer et les éventuels problèmes ou incohérences détectés. Ne produis pas encore le README final.
   >
   > **V — Validation** : Ne considère aucune information comme vraie uniquement parce qu'elle semble plausible ou parce qu'elle provient d'une IA. Vérifie les résultats, le code, les fichiers et les exigences du sujet lorsque c'est possible, et signale clairement toute information qui reste à confirmer.
   >
   > **E — Étapes** : Procède progressivement : **compréhension du sujet → audit du dépôt → identification des tâches restantes → questions nécessaires → plan de travail → réalisation**. Tu peux me proposer des choix techniques ou méthodologiques, mais attends mon accord lorsqu'une décision importante doit être prise.
   >
   > Pour le moment, commence simplement par **analyser le projet et me présenter ton diagnostic initial ainsi que les éventuelles questions indispensables pour continuer**.

### Ce que nous avons fait des réponses

| Partie | Repris tel quel | Modifié (comment, pourquoi) | Rejeté (pourquoi) |
|---|---|---|---|
| Code `sacados/`, `experiences/` | Structure du projet, algorithmes (validation, tentative, solveur à budget, softmax, tirage cumulé) et protocole de mesure | Commentaires ajoutés dans `tirage.py` ; commentaires et docstrings reformulés dans `instance.py`, `solveur.py` et `partie1.py` ; en-tête de `partie2.py` réécrit ; message de capacité dépassée de `valider` modifié, puis corrigé parce qu'il affirmait à tort « valeur < V » pour {A, B} ; températures de la partie 3 essayées à 0,08 / 0,17 / 0,33 / 0,71, puis ramenées aux valeurs imposées par l'énoncé | — |
| Tests `tests/` | Les 11 tests | — | — |
| Aide Git | Commandes de branches, de fusion et de nettoyage du dépôt (`.venv`, `__pycache__`) | — | La proposition que Claude résolve lui-même les conflits de la branche `haendel` : Haendel les a résolus sur son poste, pour garder la trace de son travail dans l'historique |
| README | Calculs, analyses, tableaux et explications | En-tête complété par le groupe ; cinq affirmations inexactes de l'analyse corrigées après relecture (§2 Q6, §4.1, §4.3, §4.4) ; durée d'exécution, commandes et liens corrigés | — |

### Comment nous avons vérifié

- **Calculs à la main** : poids et valeurs de la question 1, prédiction 2/3 pour `cours_3`, prévisions 0 %, 100 % et 5/6 pour `qualite_6`, probabilités et cumul de la question 5 (u = 0,60 → B), probabilité 2,5 % de l'uniforme sur `compromis_10`.
- **Tests unitaires** (`.\.venv\Scripts\python.exe -m unittest -v`, 11 tests) : verdicts de la question 1, indices et doublons, probabilités de la question 5, cas d'arrondi, ex aequo du glouton, `INCONNU` sur `impossible_3`, reproductibilité avec une graine.
- **Mesures confrontées à la théorie** : tirage pondéré vérifié sur 100 000 tirages (question 6), gloutons de `qualite_6` à 0 % et 100 % comme prévu, taux de `compromis_10` comparés à la probabilité exacte (question 7). Une nouvelle exécution redonne exactement les mêmes CSV et la même figure.

- **Erreurs et limites repérées dans les réponses d'IA** :
  - une commande Git proposée par l'IA (`git commit --no-edit` après une fusion interrompue) a inséré dans un message de commit les lignes de commentaire du modèle (« # Please enter a commit message… ») ;
  - l'IA a commité `experiences/approfondissement.py` sans relire son en-tête, qui affirmait à tort « 100 tentatives par graine » et des résultats « variables d'une exécution à l'autre » ; l'en-tête a été corrigé (300 tentatives, instances fixes, résultats reproductibles) ;
  - la première version du README rédigée par l'IA contenait des affirmations fausses ou trop générales, repérées à la relecture et corrigées : densités de la famille corrélée « toutes proches de 1 » (elles vont de 1,33 à 11), taux qui « baissent quand n grandit » (contredit par le tableau à 70 %), « seul le softmax garde une chance » (l'uniforme aussi), glouton qui réussit « toujours ou jamais » (vrai seulement sur ces instances).

---

## 8. Répartition du travail

D'après l'historique des commits :

| Membre | Contributions principales (parties, fichiers, fonctions) |
|---|---|
| RAINIMAMORISOA Abraham Haendel (@haendel721) | Création du dépôt ; environnement virtuel ; partie 1 : `sacados/instance.py`, `sacados/validation.py`, `sacados/solveur.py`, première version de `sacados/tirage.py`, `experiences/commun.py`, `experiences/partie1.py`, instances `cours_3` et `impossible_3`, CSV de la partie 1 ; partie 2 : `experiences/partie2.py`, instance `qualite_6`, CSV de la partie 2 ; `experiences/approfondissement.py` et instances de l'approfondissement sur sa branche ; `.gitignore` ; résolution des conflits de sa branche |
| RAKOTOZAFY Sombiniana Sylla (@sosom714) | En-tête du README ; tirage softmax et commentaires dans `sacados/tirage.py` ; `experiences/partie2.py` ; partie 3 : `experiences/partie3.py`, instance `compromis_10`, `experiences/courbe.py`, figure, `requirements.txt` ; approfondissement (script, instances, CSV) ; `experiences/tout.py` ; tests unitaires ; corrections de `validation.py`, `solveur.py` et `tirage.py` ; nettoyage du dépôt (`.venv`, `__pycache__`) ; fusions (Pull Requests) ; README final |

---

## 9. Autres aides

Personnes consultées hors du groupe, sites, documentation, livres :

- Énoncé et dépôt du sujet (RABOANARY Heriniaina Andry, ISPM).
- Livre *ChatGPT en entreprise* (Outilia) : source du cadre ACTIF-VE utilisé pour construire notre invite de départ.
- Documentation Python : module `random` (https://docs.python.org/3/library/random.html) et matplotlib (https://matplotlib.org).

---

Nous certifions que ce compte rendu décrit fidèlement le travail du groupe, que la section 7 est complète et que chacun de nous peut expliquer tout le code rendu.

| Membre | Date |
|---|---|
| RAINIMAMORISOA Abraham Haendel | 3 décembre 2026 |
| RAKOTOZAFY Sombiniana Sylla | 3 décembre 2026 |
