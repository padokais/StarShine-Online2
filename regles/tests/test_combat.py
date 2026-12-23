import random

from django.test import SimpleTestCase

from regles.combat import Combattant, combattre, des_de_degats, frapper, reduction_armure
from regles.progression import facteur_ecart, niveau_pour_xp, tenter_progression, xp_pour_niveau_suivant


def guerrier(**k):
    base = dict(nom="A", hp=300, hp_max=300, force=18, dexterite=11, melee=50, esquive=50)
    base.update(k)
    return Combattant(**base)


class DesTests(SimpleTestCase):
    def test_exemples_du_livre(self):
        self.assertEqual(sorted(des_de_degats(11)), [8, 10])  # Force 18, arme 5
        self.assertEqual(des_de_degats(7), [12])  # Force 12, arme 3
        self.assertEqual(sorted(des_de_degats(21)), [8, 8, 20])  # Force 18, arme 15
        self.assertEqual(des_de_degats(1), [])

    def test_armure(self):
        self.assertAlmostEqual(reduction_armure(1000), 0.75)
        self.assertAlmostEqual(reduction_armure(4000), 0.5)
        self.assertEqual(reduction_armure(0), 1)


class CombatTests(SimpleTestCase):
    def test_chance_de_toucher_egale(self):
        rng = random.Random(1)
        touches = sum(frapper(guerrier(), guerrier(nom="B", hp=10**9), rng).touche for _ in range(20000))
        self.assertAlmostEqual(touches / 20000, 0.5, delta=0.02)

    def test_combat_s_arrete_a_la_mort(self):
        a, b = guerrier(), guerrier(nom="B", hp=5, melee=0)
        r = combattre(a, b, random.Random(3))
        self.assertTrue(b.hp == 0 or len(r.coups) == 20)
        self.assertLessEqual(len(r.coups), 20)

    def test_orc_un_round_de_plus(self):
        a, b = guerrier(race="orc", melee=0), guerrier(nom="B", melee=0)
        self.assertEqual(len(combattre(a, b, random.Random(1)).coups), 22)

    def test_degats_comptes(self):
        a, b = guerrier(), guerrier(nom="B")
        r = combattre(a, b, random.Random(5))
        self.assertEqual(300 - b.hp, r.degats_infliges["A"])


class ProgressionTests(SimpleTestCase):
    def test_niveaux(self):
        self.assertEqual(xp_pour_niveau_suivant(1), 8000)
        self.assertEqual(xp_pour_niveau_suivant(4), 80000)
        self.assertEqual(niveau_pour_xp(7999), 1)
        self.assertEqual(niveau_pour_xp(8000), 2)
        self.assertEqual(niveau_pour_xp(360000), 10)

    def test_facteur_ecart(self):
        self.assertAlmostEqual(facteur_ecart(0), 1)
        self.assertAlmostEqual(facteur_ecart(5), 2)
        self.assertAlmostEqual(facteur_ecart(-5), 1 / 3, places=2)

    def test_progression(self):
        rng = random.Random(1)
        self.assertEqual(tenter_progression(200, 200, 1, 1, rng), 200)  # plafond
        gains = sum(tenter_progression(1, 100, 6.4, 1, rng) - 1 for _ in range(10000))
        self.assertAlmostEqual(gains / 10000, 0.7 / 6.4, delta=0.01)
        self.assertGreater(sum(tenter_progression(0, 100, 1, 1, rng) for _ in range(100)), 0)  # K5
