import random

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from carte import tutoriel
from carte.combat import attaquer_monstre
from carte.entrainement import faire_un_pas, parler, sortir
from carte.lieux import DIRECTIONS_PLATES, distance
from carte.services import DeplacementImpossible, nouvelle_partie
from catalogue.importation import importer
from comptes.services import creer_personnage
from equipement.services import bonus_de_combat, equiper

User = get_user_model()


def aller_vers(perso, cible):
    """Se déplace pas à pas jusqu'à la case voulue (en contournant l'eau)."""
    while (perso.lieu_q, perso.lieu_r) != tuple(cible):
        meilleur = None
        for code, (dq, dr) in DIRECTIONS_PLATES.items():
            q, r = perso.lieu_q + dq, perso.lieu_r + dr
            t = perso.lieu.terrains.get(f"{q},{r}")
            if t and t != "eau":
                d = distance((q, r), tuple(cible))
                if meilleur is None or d < meilleur[0]:
                    meilleur = (d, code)
        perso.pa = 180
        perso.save()
        perso = faire_un_pas(perso, meilleur[1])
    return perso


class TutorielTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        importer()
        cls.partie = nouvelle_partie(graine=1000, races=["nain", "humain", "orc", "vampire"])
        cls.compte = User.objects.create_user("novice", password="x")
        cls.perso = creer_personnage(cls.compte, "Bilbo", "nain", "combattant")

    def test_commence_au_camp(self):
        self.assertEqual(self.perso.lieu.nom, "Galerie des Apprentis")
        self.assertEqual(self.perso.tuto, 1)
        self.assertEqual(self.perso.melee, 1)
        self.assertEqual(self.perso.lieu.monstres.count(), tutoriel.BETES_SUR_LE_TERRAIN)
        self.assertEqual({m.monstre.lib for m in self.perso.lieu.monstres.select_related("monstre")}
                         - {"tuto_rat_mines", "tuto_ver_de_terre"}, set())

    def test_tutoriel_complet(self):
        p = self.perso
        points = p.lieu.points
        p = aller_vers(p, points["instructeur"])
        p = parler(p, "instructeur")
        self.assertEqual(p.tuto, 2)
        p = aller_vers(p, points["intendant"])
        p = parler(p, "intendant")
        self.assertEqual(p.tuto, 3)
        for objet in p.objets.all():
            equiper(p, objet.pk)
        p.refresh_from_db()
        self.assertEqual(p.tuto, 4)
        self.assertEqual(bonus_de_combat(p)["pp"], 3)
        p = aller_vers(p, points["poteau"])
        self.assertEqual(p.tuto, 5)
        vaincues = 0
        p.melee = p.esquive = 80
        while p.tuto == 5:
            cible = p.lieu.monstres.first()
            p = aller_vers(p, (cible.lieu_q, cible.lieu_r))
            p.pa, p.hp = 180, p.hp_max
            p.save()
            p, rapport = attaquer_monstre(p, cible.pk, random.Random(vaincues))
            vaincues += rapport["tue"]
        self.assertEqual(vaincues, 3)
        self.assertEqual(p.lieu.monstres.count(), tutoriel.BETES_SUR_LE_TERRAIN)  # elles réapparaissent
        p = aller_vers(p, points["soigneur"])
        p.hp = 5
        p.save()
        p = parler(p, "soigneur")
        self.assertEqual((p.tuto, p.hp), (7, p.hp_max))
        p = aller_vers(p, points["instructeur"])
        p = parler(p, "instructeur")
        self.assertEqual(p.tuto, 8)
        p = aller_vers(p, points["porte"])
        p = sortir(p)
        self.assertIsNone(p.lieu)
        self.assertEqual(p.tuto, tutoriel.FINI)
        self.assertEqual(p.case.indice, self.partie.capitales["nain"])

    def test_porte_fermee_avant_la_fin(self):
        p = aller_vers(self.perso, self.perso.lieu.points["porte"])
        with self.assertRaises(DeplacementImpossible):
            sortir(p)

    def test_passer_le_tutoriel(self):
        p = sortir(self.perso, passer=True)
        self.assertIsNone(p.lieu)

    def test_textes_complets(self):
        for race, camp in tutoriel.CAMPS.items():
            for etape in tutoriel.ETAPES:
                self.perso.tuto = etape
                t = tutoriel.textes(self.perso, camp)
                self.assertNotIn("{", t["dialogue"] + t["objectif"])

    def test_page(self):
        self.client.force_login(self.compte)
        r = self.client.get(reverse("carte:jeu"), REMOTE_ADDR="10.0.0.7")
        self.assertContains(r, "Tutoriel · étape 1 sur 8")
        self.assertContains(r, "Durgan Barbe-de-Fer, instructeur, t&#x27;attend")
        r = self.client.post(reverse("carte:pas", args=["n"]), HTTP_HX_REQUEST="true", REMOTE_ADDR="10.0.0.7")
        self.assertEqual(r.status_code, 200)
