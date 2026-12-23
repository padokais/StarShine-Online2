from django.test import SimpleTestCase

from regles.deplacement import cout_deplacement, pa_recuperes


class DeplacementTests(SimpleTestCase):
    def test_couts_de_base(self):
        self.assertEqual(cout_deplacement("plaine", "humain"), 4)
        self.assertEqual(cout_deplacement("montagne", "humain"), 6)
        self.assertEqual(cout_deplacement("route", "humain"), 2)
        self.assertIsNone(cout_deplacement("eau", "humain"))

    def test_terrain_favori(self):
        self.assertEqual(cout_deplacement("montagne", "nain"), 5)
        self.assertEqual(cout_deplacement("foret", "elfebois"), 5)
        self.assertEqual(cout_deplacement("foret", "nain"), 6)

    def test_minimum_et_arrondi(self):
        self.assertEqual(cout_deplacement("route", "humain", 0.5), 2)
        self.assertEqual(cout_deplacement("plaine", "humain", 2), 8)  # mal de résurrection
        self.assertEqual(cout_deplacement("desert", "humain", 1.5), 7)  # 7,5 arrondi vers le bas

    def test_recuperation_des_pa(self):
        self.assertEqual(pa_recuperes(100, 25 * 60), (102, 300))
        self.assertEqual(pa_recuperes(179, 3600), (180, 0.0))
        self.assertEqual(pa_recuperes(0, 30 * 3600), (180, 0.0))  # 30 h pour remplir la jauge
