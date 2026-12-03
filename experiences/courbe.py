"""Question 8 : courbe du taux de succès en fonction de T sur compromis_10.
  division sur le total des succès par le total des tentatives. 

Lit resultats/partie3_compromis10.csv (lancer partie3 avant).
Lancer depuis la racine : python -m experiences.courbe
"""

from .partie3 import taux_theorique
from sacados.instance import charger
import matplotlib.pyplot as plt
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")


RACINE = Path(__file__).resolve().parent.parent
CSV = RACINE / "resultats" / "partie3_compromis10.csv"
PNG = RACINE / "figures" / "taux_vs_temperature.png"


def main():
    succes, tentatives, par_graine = defaultdict(
        int), defaultdict(int), defaultdict(list)
    with open(CSV, encoding="utf-8") as f:
        for l in csv.DictReader(f):
            cle = "uniforme" if l["politique"] == "uniforme" else float(
                l["temperature"])
            succes[cle] += int(l["succes"])
            tentatives[cle] += int(l["tentatives"])
            par_graine[cle].append(int(l["succes"]) / int(l["tentatives"]))

    taux = {k: succes[k] / tentatives[k] for k in succes}
    Ts = sorted(k for k in taux if k != "uniforme")  # inclut T = 0 (glouton)

    objets = charger("compromis_10")["objets"]
    T_fin = [i / 1000 for i in range(1, 2001)]

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(T_fin, [taux_theorique(objets, T) for T in T_fin], ":", color="gray",
            label="probabilité théorique (calcul exact)")
    for T in Ts:
        ax.scatter([T] * len(par_graine[T]), par_graine[T],
                   s=12, color="tab:blue", alpha=0.35)
    ax.plot(Ts, [taux[T] for T in Ts], "o-", color="tab:blue",
            label="softmax mesuré (total des 3 graines)")
    ax.scatter([0], [taux[0.0]], s=80, marker="s", color="tab:red", zorder=3,
               label=f"glouton densité T = 0 : {taux[0.0]:.1%}")
    ax.axhline(taux["uniforme"], ls="--", color="tab:green",
               label=f"référence uniforme : {taux['uniforme']:.1%}")
    meilleur = max(Ts, key=lambda T: taux[T])
    ax.annotate(f"meilleur : T = {meilleur}\n{taux[meilleur]:.1%}",
                (meilleur, taux[meilleur]), xytext=(
                    meilleur + 0.25, taux[meilleur] + 0.03),
                arrowprops=dict(arrowstyle="->"))
    ax.set_xlabel("Température T")
    ax.set_ylabel("Taux de succès (succès / tentatives)")
    ax.set_title(
        "compromis_10 — densités normalisées, graines 101/202/303, 300 tentatives/graine")
    ax.set_ylim(-0.02, 0.75)
    ax.grid(alpha=0.3)
    ax.legend(loc="upper right", fontsize=9)
    PNG.parent.mkdir(exist_ok=True)
    fig.tight_layout()
    fig.savefig(PNG, dpi=150)
    print(
        f"-> {PNG.relative_to(RACINE)}  (meilleur réglage : T = {meilleur}, {taux[meilleur]:.4f})")


if __name__ == "__main__":
    main()
