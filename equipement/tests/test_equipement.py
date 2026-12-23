import random

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from carte.entrainement import sortir
from carte.services import nouvelle_partie
from catalogue.importation import importer
from catalogue.models import Arme, Armure
from comptes.services import creer_personnage
from equipement import services
from equipement.services import EquipementImpossible
from regles.combat import Combattant, frapper

User = get_user_model()


class EquipementTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        importer()
        cls.partie = nouvelle_partie(graine=1000, races=["nain", "humain", "orc", "vampire"])
        cls.compte = User.objects.create_user("forgeron", password="x")
        cls.perso = sortir(creer_personnage(cls.compte, "Gimli", "nain", "combattant"), passer=True)

    def test_acheter_et_porter_un_couteau(self):
        couteau = Arme.objects.get(nom="Couteau")
        objet = services.acheter(self.perso, "arme", couteau.pk)
        self.perso.refresh_from_db()
        self.assertEqual(self.perso.star, 675 - couteau.prix)
        services.equiper(self.perso, objet.pk)
        self.assertEqual(services.portes(self.perso)["main_droite"].arme, couteau)
        self.assertEqual(services.bonus_de_combat(self.perso)["degats"], couteau.degat)

    def test_coefficient_insuffisant(self):
        epee = Arme.objects.get(nom="Epée courte")  # coefficient 560 : force 17 × mêlée 1 ne suffit pas
        objet = services.acheter(self.perso, "arme", epee.pk)
        with self.assertRaises(EquipementImpossible):
            services.equiper(self.perso, objet.pk)
        self.perso.melee = 40
        self.perso.save()
        services.equiper(self.perso, objet.pk)

    def test_armure(self):
        ceinture = Armure.objects.get(nom="Ceinture en lin")  # niveau 3
        objet = services.acheter(self.perso, "armure", ceinture.pk)
        with self.assertRaises(EquipementImpossible):
            services.equiper(self.perso, objet.pk)
        chausson = services.acheter(self.perso, "armure", Armure.objects.get(nom="Chausson en lin").pk)
        self.perso.niveau = 2
        self.perso.save()
        services.equiper(self.perso, chausson.pk)
        self.assertEqual(services.bonus_de_combat(self.perso)["pp"], 1)

    def test_deux_mains_libere_l_autre_main(self):
        self.perso.melee = self.perso.blocage = 200
        self.perso.star = 10000
        self.perso.save()
        bouclier = services.acheter(self.perso, "arme", Arme.objects.get(nom="Bouclier en bois").pk)
        services.equiper(self.perso, bouclier.pk)
        hache = services.acheter(self.perso, "arme", Arme.objects.get(nom="Hache à 2 mains").pk)
        services.equiper(self.perso, hache.pk)
        portes = services.portes(self.perso)
        self.assertNotIn("main_gauche", portes)
        self.assertEqual(portes["main_droite"].arme.nom, "Hache à 2 mains")

    def test_pas_d_achat_hors_de_la_capitale(self):
        self.perso.case = self.partie.cases.exclude(ville="nain").first()
        self.perso.save()
        with self.assertRaises(EquipementImpossible):
            services.acheter(self.perso, "arme", Arme.objects.get(nom="Couteau").pk)

    def test_stars_et_revente(self):
        self.perso.star = 5
        self.perso.save()
        with self.assertRaises(EquipementImpossible):
            services.acheter(self.perso, "arme", Arme.objects.get(nom="Couteau").pk)
        self.perso.star = 100
        self.perso.save()
        objet = services.acheter(self.perso, "arme", Arme.objects.get(nom="Couteau").pk)
        self.assertEqual(services.vendre(self.perso, objet.pk), 4)  # 12 / 2,5

    def test_sac_limite(self):
        self.perso.star = 10**6
        self.perso.save()
        for _ in range(20):
            services.acheter(self.perso, "arme", Arme.objects.get(nom="Couteau").pk)
        with self.assertRaises(EquipementImpossible):
            services.acheter(self.perso, "arme", Arme.objects.get(nom="Couteau").pk)

    def test_bouclier_au_combat(self):
        rng = random.Random(1)
        avec = sum(frapper(Combattant("A", 1, 1, 30, 10, 100, 0), Combattant("B", 10**6, 10**6, 10, 15, 0, 0, blocage=300, bouclier=50), rng).bloque
                   for _ in range(2000))
        self.assertGreater(avec, 100)

    def test_page(self):
        self.client.force_login(self.compte)
        r = self.client.get(reverse("equipement:page"), REMOTE_ADDR="10.0.0.5")
        self.assertContains(r, "Forgeron")
        r = self.client.post(reverse("equipement:acheter", args=["arme", Arme.objects.get(nom="Couteau").pk]),
                             HTTP_HX_REQUEST="true", REMOTE_ADDR="10.0.0.5")
        self.assertContains(r, "Tu achètes Couteau")
