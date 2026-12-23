from django.test import SimpleTestCase

from regles.creation import COMBATTANT, MAGICIEN, caracteristiques_de_depart
from regles.races import RACES


class CreationTests(SimpleTestCase):
    def test_exemple_du_livre(self):
        # Ch. 1.2 : vie 16, énergie 11 -> 300 HP, 110 MP (barbare sans bonus de classe).
        d = caracteristiques_de_depart("barbare", MAGICIEN)
        self.assertEqual(d.vie, 16)
        self.assertEqual(d.hp_max, 300)
        self.assertEqual(d.energie, 12)
        self.assertEqual(d.mp_max, 120)

    def test_bonus_de_classe(self):
        c = caracteristiques_de_depart("humain", COMBATTANT)
        m = caracteristiques_de_depart("humain", MAGICIEN)
        self.assertEqual((c.vie, c.force, c.dexterite), (14, 13, 14))
        self.assertEqual((m.energie, m.volonte, m.puissance), (14, 14, 13))
        self.assertEqual((c.ecoles_magie, c.facteur_magie), (0, 2.0))
        self.assertEqual((m.ecoles_magie, m.facteur_magie), (1, 1.0))

    def test_toutes_les_races(self):
        for code in RACES:
            for classe in (COMBATTANT, MAGICIEN):
                d = caracteristiques_de_depart(code, classe)
                self.assertEqual(d.pa, 180)
                self.assertGreater(d.hp_max, 0)

    def test_classe_inconnue(self):
        with self.assertRaises(ValueError):
            caracteristiques_de_depart("nain", "voleur")
