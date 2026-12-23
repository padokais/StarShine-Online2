from collections import Counter
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from carte.generation import ECART_EQUILIBRE, generer
from carte.globe import construire
from carte.services import DeplacementImpossible, deplacer, globe, mettre_a_jour_pa, nouvelle_partie
from carte.entrainement import sortir
from comptes.services import creer_personnage
from regles.deplacement import EAU, ROUTE, cout_deplacement

User = get_user_model()
RACES = ["nain", "humain", "orc", "elfebois"]


class GlobeTests(SimpleTestCase):
    def test_nombre_de_cases(self):
        for n in (1, 2, 5, 60):
            g = construire(n)
            self.assertEqual(g.taille, 10 * n * n + 2)
            self.assertEqual(Counter(map(len, g.voisins)), Counter({5: 12, 6: g.taille - 12}))

    def test_voisinage_symetrique(self):
        g = construire(5)
        for c, vs in enumerate(g.voisins):
            for v in vs:
                self.assertIn(c, g.voisins[v])


class GenerationTests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.globe = construire(60)
        cls.carte = generer(cls.globe, RACES, 1000)

    def test_meme_graine_meme_carte(self):
        autre = generer(self.globe, RACES, 1000)
        self.assertEqual(autre.terrains, self.carte.terrains)
        self.assertEqual(autre.capitales, self.carte.capitales)

    def test_eau_comme_l_ancienne_carte(self):
        part = self.carte.terrains.count(EAU) / len(self.carte.terrains)
        self.assertAlmostEqual(part, 0.065, delta=0.003)

    def test_pentagones_en_mer(self):
        for c in range(self.globe.taille):
            if self.globe.est_pentagone(c):
                self.assertEqual(self.carte.terrains[c], EAU)

    def test_capitales_equilibrees_et_eloignees(self):
        utiles = self.carte.equilibre
        moyenne = sum(utiles.values()) / len(utiles)
        for u in utiles.values():
            self.assertLessEqual(abs(u - moyenne), ECART_EQUILIBRE * moyenne)
        caps = list(self.carte.capitales.values())
        for i, a in enumerate(caps):
            d = self.globe.distances(a)
            for b in caps[i + 1:]:
                self.assertGreater(d[b], 40)

    def test_terrain_favori_pres_de_la_capitale(self):
        proches = self.globe.distances(self.carte.capitales["nain"], limite=6)
        self.assertGreaterEqual(sum(self.carte.terrains[c] == "montagne" for c in proches), 15)

    def test_routes_entre_capitales(self):
        self.assertGreater(self.carte.terrains.count(ROUTE), 100)


class JeuTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.partie = nouvelle_partie(graine=1000, races=RACES)
        cls.compte = User.objects.create_user("joueur", password="x")
        cls.perso = creer_personnage(cls.compte, "Gimli", "nain", "combattant")
        cls.perso = sortir(cls.perso, passer=True)  # ces tests se passent sur le globe

    def test_place_a_sa_capitale(self):
        self.assertEqual(self.perso.case.indice, self.partie.capitales["nain"])

    def test_race_non_ouverte_hors_carte(self):
        autre = creer_personnage(User.objects.create_user("v", password="x"), "Drac", "vampire", "magicien")
        self.assertIsNone(autre.case)

    def _voisine(self, accessible=True):
        g = globe(60)
        cases = dict(self.partie.cases.filter(indice__in=g.voisins[self.perso.case.indice])
                     .values_list("indice", "terrain"))
        for indice, terrain in cases.items():
            if (terrain != EAU) == accessible:
                return indice, terrain
        self.skipTest("pas de case voisine du type voulu")

    def test_deplacement_coute_des_pa(self):
        indice, terrain = self._voisine()
        perso = deplacer(self.perso, indice)
        self.assertEqual(perso.case.indice, indice)
        self.assertEqual(perso.pa, 180 - cout_deplacement(terrain, "nain"))

    def test_une_case_a_la_fois(self):
        g = globe(60)
        loin = next(c for c, d in g.distances(self.perso.case.indice, limite=2).items() if d == 2)
        with self.assertRaises(DeplacementImpossible):
            deplacer(self.perso, loin)

    def test_pas_assez_de_pa(self):
        indice, _ = self._voisine()
        self.perso.pa = 1
        self.perso.save()
        with self.assertRaises(DeplacementImpossible):
            deplacer(self.perso, indice)

    def test_recuperation_des_pa(self):
        self.perso.pa = 100
        self.perso.pa_maj = timezone.now() - timedelta(minutes=35)
        mettre_a_jour_pa(self.perso)
        self.assertEqual(self.perso.pa, 103)
        # Les 5 minutes restantes ne sont pas perdues.
        self.assertAlmostEqual((timezone.now() - self.perso.pa_maj).total_seconds(), 300, delta=5)

    def test_pages(self):
        self.client.force_login(self.compte)
        r = self.client.get(reverse("carte:jeu"), REMOTE_ADDR="10.0.0.9")
        self.assertContains(r, "<svg")
        self.assertContains(r, "Capitale Nain")
        self.assertContains(r, 'class="rosace"')
        indice, _ = self._voisine()
        r = self.client.post(reverse("carte:aller", args=[indice]), HTTP_HX_REQUEST="true", REMOTE_ADDR="10.0.0.9")
        self.assertContains(r, 'id="jeu"')
        self.assertNotContains(r, "<html")
        # Les nombres du dessin ne doivent jamais être écrits à la française (virgule).
        self.assertNotRegex(r.content.decode(), r'(width|height|cx|cy|x|y)="-?\d+,\d')

    def test_routes_sans_triangle(self):
        # Le tracé d'une route ne relie jamais trois cases deux à deux (pas de triangle).
        liens = {c.indice: set(c.routes) for c in self.partie.cases.exclude(routes=[])}
        for a, voisines in liens.items():
            for b in voisines:
                self.assertIn(a, liens[b])
                self.assertFalse(voisines & liens[b] - {a, b}, f"triangle autour de {a}, {b}")

    def test_capitale_sur_quatorze_cases(self):
        self.assertEqual(self.partie.cases.filter(ville="nain").count(), 14)

    def test_deux_routes_par_capitale(self):
        for race in RACES:
            zone = set(self.partie.cases.filter(ville=race).values_list("indice", flat=True))
            sorties = sum(1 for c in self.partie.cases.filter(indice__in=zone) for v in c.routes if v not in zone)
            self.assertGreaterEqual(sorties, 2, race)

    def test_rosace(self):
        from carte.services import rosace, _projection
        g = globe(60)
        centre = self.perso.case.indice
        directions = rosace(g, centre, _projection(g, centre, 1000))
        self.assertEqual(sorted(directions.values()), sorted(g.voisins[centre]))
        self.assertEqual(len(directions), 6)

    def test_rosace_alignee_sur_le_dessin(self):
        # Après rotation de la vue, chaque voisine est à moins de 5° de sa direction.
        import math
        from carte.services import DIRECTIONS, _projection, rosace
        g = globe(60)
        for centre in list(self.partie.capitales.values()) + [5000, 20000]:
            plan = _projection(g, centre, 1000)
            cx, cy = plan(g.positions[centre])
            angles = {code: angle for code, _, angle in DIRECTIONS}
            for code, v in rosace(g, centre, plan).items():
                x, y = plan(g.positions[v])
                a = math.degrees(math.atan2(cy - y, x - cx))
                self.assertLess(abs((a - angles[code] + 180) % 360 - 180), 5)

    def test_planisphere(self):
        self.client.force_login(self.compte)
        for url in (reverse("carte:planisphere") + f"?p={self.partie.pk}",):
            r = self.client.get(url, REMOTE_ADDR="10.0.0.9")
            self.assertEqual(r["Content-Type"], "image/png")
            self.assertTrue(r.content.startswith(b"\x89PNG"))
