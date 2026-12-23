from django.test import TestCase

from catalogue.importation import importer
from catalogue.models import Batiment, Classe, ClassePlafond, Monstre


class ImportationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.bilan = importer()

    def test_volumes(self):
        self.assertEqual(self.bilan, {"monstres": 194, "classes": 39, "batiments": 252, "armes": 85, "armures": 146})

    def test_reimport_sans_doublon(self):
        self.assertEqual(importer(), self.bilan)
        self.assertEqual(ClassePlafond.objects.filter(classe__nom="Sage").count(),
                         ClassePlafond.objects.filter(classe__nom="Sage").values("competence").distinct().count())

    def test_monstre(self):
        lapin = Monstre.objects.get(lib="lapin")
        self.assertEqual((lapin.niveau, lapin.hp, lapin.type), (1, 60, Monstre.BETE))
        self.assertIn("plaines", lapin.description)
        self.assertEqual(lapin.origine["lib"], "lapin")

    def test_arbre_des_classes(self):
        paladin = Classe.objects.get(nom="Paladin")
        self.assertEqual(paladin.precedente.nom, "Guerrier")
        self.assertEqual(paladin.precedente.precedente.nom, "Combattant")
        self.assertEqual(paladin.requis.get(competence="sort_vie").valeur, 50)
        self.assertTrue(Classe.objects.filter(nom="Dresseur de l'ombre").exists())

    def test_bug_cl5_plafond_unique_du_sage(self):
        self.assertEqual(ClassePlafond.objects.get(classe__nom="Sage", competence="sort_vie").valeur, 550)

    def test_points_de_victoire_et_armes_de_siege(self):
        self.assertEqual(
            [Batiment.objects.get(id=i).point_victoire for i in (2, 3, 4, 10, 11, 12)],
            [5, 10, 20, 4, 8, 12],
        )
        self.assertEqual(Batiment.objects.get(nom="Trébuchet").bonus["portee"], 3)
        self.assertEqual(Batiment.objects.get(nom="Baliste").bonus["portee"], 1)

    def test_textes_reparés(self):
        self.assertFalse(Batiment.objects.filter(nom__contains="Ã").exists())
        self.assertFalse(Batiment.objects.filter(nom__contains="?").exists())
        self.assertTrue(Batiment.objects.filter(nom="Puits à essence").exists())

    def test_aucun_monstre_sans_nom(self):
        self.assertFalse(Monstre.objects.filter(nom="").exists())
        self.assertEqual(Monstre.objects.get(id=53).nom, "Ours polaire")
