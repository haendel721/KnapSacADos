"""Relance toutes les expériences dans l'ordre.
   

Lancer depuis la racine du projet avec la commande : python -m experiences.tout
ou en cas d'echec, .\.venv\Scripts\python.exe -m experiences.tout"""

from . import approfondissement, courbe, partie1, partie2, partie3

for nom, module in [("PARTIE 1", partie1), ("PARTIE 2", partie2), ("PARTIE 3", partie3),
                    ("COURBE", courbe), ("APPROFONDISSEMENT", approfondissement)]:
    print(f"\n========== {nom} ==========")
    module.main()
