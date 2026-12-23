from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from comptes.models import Alerte, AutorisationIP, Connexion
from comptes.multicompte import enregistrer_visite, purger_ip
from comptes.services import creer_personnage

User = get_user_model()


class PersonnageUniqueTests(TestCase):
    def test_un_seul_personnage_par_compte(self):
        compte = User.objects.create_user("alice", password="x")
        creer_personnage(compte, "Alice", "nain", "combattant")
        with self.assertRaises(IntegrityError):
            creer_personnage(compte, "Alice2", "orc", "magicien")

    def test_inscription_cree_compte_et_personnage(self):
        r = self.client.post(
            reverse("comptes:inscription"),
            {"username": "bob", "password1": "Motdepasse-solide-42", "password2": "Motdepasse-solide-42",
             "nom": "Bob", "race": "troll", "classe": "magicien"},
            REMOTE_ADDR="10.0.0.1",
        )
        self.assertRedirects(r, reverse("comptes:accueil"))
        perso = User.objects.get(username="bob").personnage
        self.assertEqual((perso.race, perso.hp, perso.pa), ("troll", perso.hp_max, 180))

    def test_nom_de_personnage_unique_sans_casse(self):
        creer_personnage(User.objects.create_user("a", password="x"), "Gorkush", "orc", "combattant")
        r = self.client.post(
            reverse("comptes:inscription"),
            {"username": "b", "password1": "Motdepasse-solide-42", "password2": "Motdepasse-solide-42",
             "nom": "gorkush", "race": "orc", "classe": "combattant"},
        )
        self.assertContains(r, "Ce nom est déjà pris.")


class MulticompteTests(TestCase):
    def setUp(self):
        self.a = User.objects.create_user("a", password="x")
        self.b = User.objects.create_user("b", password="x")

    def test_meme_compte_plusieurs_ip(self):
        self.assertTrue(enregistrer_visite(self.a, "1.1.1.1", "nav"))
        self.assertTrue(enregistrer_visite(self.a, "2.2.2.2", "nav"))
        self.assertFalse(Alerte.objects.exists())

    def test_second_compte_sur_la_meme_ip_bloque_et_signale(self):
        self.assertTrue(enregistrer_visite(self.a, "1.1.1.1", "nav-a"))
        self.assertFalse(enregistrer_visite(self.b, "1.1.1.1", "nav-b"))
        # Le premier arrivé continue de jouer.
        self.assertTrue(enregistrer_visite(self.a, "1.1.1.1", "nav-a"))
        alerte = Alerte.objects.get(type=Alerte.IP_PARTAGEE)
        self.assertEqual(set(alerte.comptes.all()), {self.a, self.b})
        self.assertEqual(Alerte.objects.count(), 1)  # pas de doublon

    def test_accord_des_admins_debloque(self):
        enregistrer_visite(self.a, "1.1.1.1", "nav-a")
        autorisation = AutorisationIP.objects.create(ip="1.1.1.1")
        autorisation.comptes.set([self.a, self.b])
        self.assertTrue(enregistrer_visite(self.b, "1.1.1.1", "nav-b"))
        self.assertFalse(Alerte.objects.exists())

    def test_meme_navigateur_signale_sans_bloquer(self):
        enregistrer_visite(self.a, "1.1.1.1", "nav")
        self.assertTrue(enregistrer_visite(self.b, "2.2.2.2", "nav"))
        self.assertTrue(Alerte.objects.filter(type=Alerte.NAVIGATEUR).exists())

    @override_settings(SSO_FENETRE_MULTICOMPTE=30)
    def test_vieille_visite_ignoree(self):
        enregistrer_visite(self.a, "1.1.1.1", "nav-a")
        Connexion.objects.update(derniere=timezone.now() - timedelta(days=31))
        self.assertTrue(enregistrer_visite(self.b, "1.1.1.1", "nav-b"))

    def test_middleware_redirige_vers_la_demande(self):
        self.client.force_login(self.a)
        self.client.get(reverse("comptes:accueil"), REMOTE_ADDR="1.1.1.1")
        self.client.force_login(self.b)
        r = self.client.get(reverse("comptes:accueil"), REMOTE_ADDR="1.1.1.1")
        self.assertRedirects(r, reverse("comptes:ip_partagee"))
        r = self.client.post(reverse("comptes:ip_partagee"), {"motif": "Mon frère"}, REMOTE_ADDR="1.1.1.1")
        self.assertTrue(Alerte.objects.filter(type=Alerte.DEMANDE, comptes=self.b).exists())

    @override_settings(SSO_DUREE_CONSERVATION_IP=180)
    def test_purge_des_ip(self):
        enregistrer_visite(self.a, "1.1.1.1", "nav")
        enregistrer_visite(self.a, "2.2.2.2", "nav")
        Connexion.objects.filter(ip="1.1.1.1").update(derniere=timezone.now() - timedelta(days=181))
        self.assertEqual(purger_ip(), 1)
        self.assertEqual(list(Connexion.objects.values_list("ip", flat=True)), ["2.2.2.2"])


class AdminTests(TestCase):
    def test_bandeau_d_alertes(self):
        admin = User.objects.create_superuser("admin", password="x")
        a = User.objects.create_user("a", password="x")
        b = User.objects.create_user("b", password="x")
        enregistrer_visite(a, "1.1.1.1", "n1")
        enregistrer_visite(b, "1.1.1.1", "n2")
        self.client.force_login(admin)
        self.assertContains(self.client.get("/admin/"), "alerte de multicompte à examiner")
