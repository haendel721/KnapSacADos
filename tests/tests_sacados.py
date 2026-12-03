import unittest
import random

from sacados.validation import valider
from sacados.tirage import (
    choisir, normaliser, probabilites_softmax, qualites, tirer_selon
)
COURS = [(4, 7), (3, 5), (3, 5)]


class TestValider(unittest.TestCase):

    def test_question_1(self):
        """Vérifie la validité de différentes combinaisons d'objets."""
        self.assertFalse(valider(COURS, 6, 10, [0, 1])[0])   # {A,B} poids 7
        self.assertFalse(valider(COURS, 6, 10, [0])[0])      # {A} valeur 7
        self.assertTrue(valider(COURS, 6, 10, [1, 2])[0])    # {B,C} témoin

    def test_indices_et_doublons(self):
        """Vérifie que les indices invalides et les doublons sont détectés."""
        self.assertIn("indice", valider(COURS, 6, 10, [3])[1])
        self.assertIn("indice", valider(COURS, 6, 10, [-1])[1])
        self.assertIn("doublon", valider(COURS, 6, 10, [1, 1])[1])

    def test_ordre_capacite_avant_cible(self):
        """Vérifie que la capacité est signalée avant l'atteinte de la cible."""
        # {A,B} viole la capacité ET atteint la cible : c'est la capacité qui est signalée.
        self.assertIn("capacité", valider(COURS, 6, 10, [0, 1])[1])
    
class TestTirage(unittest.TestCase):

    def test_qualites(self):
        """Vérifie le calcul des qualités selon la valeur et la densité."""
        self.assertEqual(qualites(COURS, "valeur"), [7, 5, 5])
        self.assertAlmostEqual(qualites(COURS, "densite")[0], 1.75)

    def test_normaliser(self):
        """Vérifie la normalisation des scores entre 0 et 1."""
        self.assertEqual(normaliser([2, 4, 6]), [0, 0.5, 1])
        self.assertEqual(normaliser([3, 3]), [1, 1])

    def test_question_5(self):
        """Vérifie les probabilités softmax et le tirage selon ces probabilités."""
        p = probabilites_softmax(qualites(COURS, "densite"), 0.10)
        self.assertAlmostEqual(sum(p), 1)
        self.assertAlmostEqual(p[0], 0.5350, places=4)
        self.assertAlmostEqual(p[1], 0.2325, places=4)
        self.assertEqual(tirer_selon(p, 0.60), 1)  # B

    def test_arrondi(self):
        """Vérifie que le dernier candidat est choisi en cas d'erreur d'arrondi."""
        # Cumul qui n'atteint jamais u : on renvoie le dernier candidat.
        self.assertEqual(tirer_selon([0.3, 0.3, 0.3999999], 0.99999999), 2)

    def test_glouton(self):
        """Vérifie que les meilleurs scores sont choisis uniformément en cas d'égalité."""
        rng = random.Random(0)
        scores = [0.2, 0.9, 0.9, 0.1]
        tires = {choisir([0, 1, 2, 3], rng, scores, 0) for _ in range(200)}
        self.assertEqual(tires, {1, 2})  # ex aequo départagés uniformément
if __name__ == "__main__":
    unittest.main()