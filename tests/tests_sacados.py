import unittest

from sacados.validation import valider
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
        
if __name__ == "__main__":
    unittest.main()