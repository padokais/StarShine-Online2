import random
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from carte.combat import ActionImpossible, attaquer_monstre, ressusciter
from carte.models import MonstreSurCarte
from carte.peuplement import NIVEAU_MAX, niveaux_des_zones, terrains_du_monstre
from carte.services import DeplacementImpossible, deplacer, globe, nouvelle_partie
from catalogue.importation import importer
from catalogue.models import Monstre
from comptes.services import creer_personnage
from regles.deplacement import EAU

User = get_user_model()


class MonstresTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        importer()
        cls.partie = nouvelle_partie(graine=1000, races=["nain", "humain", "orc", "elfebois"])
        cls.compte = User.objects.create_user("joueur", password="x")
        cls.perso = creer_personnage(cls.compte, "Gimli", "nain", "combattant")

    def poser(self, lib="lapin", hp=None):
        m = Monstre.objects.get(lib=lib)
        return MonstreSurCarte.objects.create(case=self.perso.case, monstre=m, hp=hp or m.hp,
                                              mort_naturelle=timezone.now() + timedelta(days=30))

    def test_peuplement(self):
        monstres = MonstreSurCarte.objects.filter(case__partie=self.partie).select_related("case", "monstre")
        self.assertGreater(monstres.count(), 1000)
        for msc in monstres[:300]:
            self.assertNotEqual(msc.case.terrain, EAU)
            self.assertEqual(msc.case.ville, "")
            self.assertLessEqual(msc.monstre.niveau, NIVEAU_MAX)
            self.assertIn(msc.case.sous_terrain or msc.case.terrain, terrains_du_monstre(msc.monstre))

    def test_monstres_faibles_pres_des_capitales(self):
        zones = niveaux_des_zones(globe(60), self.partie)
        pres = MonstreSurCarte.objects.filter(case__partie=self.partie, case__indice__in=[c for c, n in zones.items() if n <= 3])
        loin = MonstreSurCarte.objects.filter(case__partie=self.partie, case__indice__in=[c for c, n in zones.items() if n >= 15])
        moyenne = lambda qs: sum(m.monstre.niveau for m in qs) / max(1, qs.count())
        self.assertLess(moyenne(pres), 6)
        self.assertGreater(moyenne(loin), 10)

    def test_tuer_un_lapin(self):
        # Un personnage aguerri (mêlée 60) : un débutant à 1 touche rarement un lapin.
        self.perso.melee = 60
        self.perso.save()
        lapin = self.poser(hp=1)
        perso, rapport = attaquer_monstre(self.perso, lapin.pk, random.Random(2))
        self.assertTrue(rapport["tue"])
        self.assertFalse(MonstreSurCarte.objects.filter(pk=lapin.pk).exists())
        self.assertEqual(perso.pa, 180 - 7)
        self.assertGreater(perso.xp, 0)
        self.assertGreaterEqual(perso.star, 675)

    def test_monstre_blesse_reste_blesse(self):
        ours = self.poser("ours_noir")
        _, rapport = attaquer_monstre(self.perso, ours.pk, random.Random(4))
        ours.refresh_from_db()
        self.assertEqual(ours.hp, rapport["pv_monstre"])

    def test_monstre_ailleurs_ou_sans_pa(self):
        lapin = self.poser()
        lapin.case = self.partie.cases.exclude(pk=self.perso.case_id).first()
        lapin.save()
        with self.assertRaises(ActionImpossible):
            attaquer_monstre(self.perso, lapin.pk)
        proche = self.poser()
        self.perso.pa = 6
        self.perso.save()
        with self.assertRaises(ActionImpossible):
            attaquer_monstre(self.perso, proche.pk)

    def test_mort_et_resurrection(self):
        self.perso.hp = 1
        self.perso.save()
        boss = self.poser("ours_polaire")
        for graine in range(50):
            perso, rapport = attaquer_monstre(self.perso, boss.pk, random.Random(graine))
            if rapport["mort"]:
                break
            self.perso.refresh_from_db()
        self.assertTrue(perso.mort)
        voisine = globe(60).voisins[perso.case.indice][0]
        with self.assertRaises(DeplacementImpossible):
            deplacer(perso, voisine)
        perso = ressusciter(perso)
        self.assertEqual(perso.hp, perso.hp_max // 5)
        self.assertEqual(perso.case.indice, self.partie.capitales["nain"])
        self.assertGreater(perso.mal_resurrection_jusqu, timezone.now() + timedelta(hours=11))

    def test_page_et_attaque(self):
        lapin = self.poser(hp=1)
        self.perso.melee = 60
        self.perso.save()
        self.client.force_login(self.compte)
        r = self.client.get(reverse("carte:jeu"), REMOTE_ADDR="10.0.0.9")
        self.assertContains(r, "Sur ta case")
        r = self.client.post(reverse("carte:attaquer", args=[lapin.pk]), HTTP_HX_REQUEST="true", REMOTE_ADDR="10.0.0.9")
        self.assertContains(r, "Combat contre Lapin")
