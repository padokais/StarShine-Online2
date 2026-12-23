import math
import random
from functools import lru_cache

from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from regles.deplacement import TERRAINS, cout_deplacement, pa_recuperes
from regles.races import RACES

from .generation import generer
from .globe import construire, contour, produit, repere_local
from .models import Case, MonstreSurCarte, Partie

NOMBRE_RACES_AU_DEPART = 4  # ch. 4


@lru_cache(maxsize=2)
def globe(n):
    return construire(n)


@transaction.atomic
def nouvelle_partie(graine=None, races=None, n=60) -> Partie:
    graine = random.randrange(10**9) if graine is None else graine
    races = races or random.Random(graine).sample(sorted(RACES), NOMBRE_RACES_AU_DEPART)
    carte = generer(globe(n), races, graine)
    # Une nouvelle partie remplace l'ancienne (ch. 10 : nouvelle carte, personnages remis à zéro).
    # L'archivage du classement final viendra avec la fin de partie.
    Partie.objects.all().delete()
    partie = Partie.objects.create(graine=carte.graine, n=n, races=races, capitales=carte.capitales)
    Case.objects.bulk_create(
        (Case(partie=partie, indice=i, terrain=t, sous_terrain=carte.sous_terrains.get(i, ""),
              routes=sorted(carte.routes.get(i, ())), ville=carte.villes.get(i, ""))
         for i, t in enumerate(carte.terrains)),
        batch_size=2000,
    )
    partie.image_monde = planisphere_png(globe(n), carte)
    partie.save(update_fields=["image_monde"])
    from .peuplement import peupler

    peupler(globe(n), partie, random.Random(carte.graine))
    return partie


@lru_cache(maxsize=1)
def images_monstres():
    """Nom interne d'un monstre → fichier de son image (dossier static/img/monstre)."""
    from django.conf import settings

    dossier = settings.BASE_DIR / "static" / "img" / "monstre"
    return {f.stem: f.name for f in dossier.iterdir()} if dossier.exists() else {}


def image_du_monstre(monstre):
    """Image d'un monstre : la sienne (petites bêtes du tutoriel) ou celle de son nom interne."""
    nom = monstre.origine.get("image") or monstre.lib
    return "img/monstre/" + images_monstres().get(nom, "inconnu.png")


def placer_a_la_capitale(personnage, partie):
    capitale = partie.capitales.get(personnage.race)
    personnage.case = partie.cases.get(indice=capitale) if capitale is not None else None


def mettre_a_jour_pa(personnage, maintenant=None):
    """+1 PA toutes les 10 min, calculé à la demande depuis la dernière mise à jour."""
    maintenant = maintenant or timezone.now()
    ecoule = (maintenant - personnage.pa_maj).total_seconds()
    pa, reste = pa_recuperes(personnage.pa, ecoule)
    if pa != personnage.pa or reste == 0:
        personnage.pa = pa
        personnage.pa_maj = maintenant - timezone.timedelta(seconds=reste)


def multiplicateur_deplacement(perso):
    """Mal de résurrection : déplacements ×2 pendant 12 h (ch. 3.5)."""
    if perso.mal_resurrection_jusqu and perso.mal_resurrection_jusqu > timezone.now():
        return 2.0
    return 1.0


class DeplacementImpossible(Exception):
    pass


@transaction.atomic
def deplacer(personnage, indice_cible):
    from comptes.models import Personnage

    perso = Personnage.objects.select_for_update().select_related("case__partie").get(pk=personnage.pk)
    mettre_a_jour_pa(perso)
    depart = perso.case
    if perso.lieu_id:
        raise DeplacementImpossible("Tu n'es pas sur le globe.")
    if depart is None:
        raise DeplacementImpossible("Ton personnage n'est pas sur la carte.")
    g = globe(depart.partie.n)
    if indice_cible not in g.voisins[depart.indice]:
        raise DeplacementImpossible("On ne se déplace que d'une case à la fois.")
    if perso.mort:
        raise DeplacementImpossible("Tu es mort : retourne d'abord à ta capitale.")
    cible = depart.partie.cases.get(indice=indice_cible)
    cout = cout_deplacement(cible.terrain, perso.race, multiplicateur_deplacement(perso))
    if cout is None:
        raise DeplacementImpossible("On ne peut pas aller sur l'eau.")
    if perso.pa < cout:
        raise DeplacementImpossible(f"Il faut {cout} PA pour aller là.")
    perso.pa -= cout
    perso.case = cible
    perso.save(update_fields=["pa", "pa_maj", "case"])
    return perso


RAYON_VUE = 6  # champ de vision : un cercle d'environ 13 cases de diamètre
RAYON_CERCLE = 6.5  # en pas (distance entre deux centres de cases)

# Couleur de chaque race sur le globe et la mini-carte.
COULEURS_RACES = {
    "barbare": "#e8eef2", "elfebois": "#3fa34d", "elfehaut": "#58b6e8", "humain": "#f2c230",
    "humainnoir": "#7b4fb3", "mortvivant": "#8fd16a", "nain": "#d4782b", "orc": "#b33a2e",
    "scavenger": "#e6d38a", "troll": "#2f7f73", "vampire": "#d6336c",
}


def alignement(g, centre):
    """Angle (en radians) dont tourner la vue pour que les 6 voisines de la case tombent
    exactement sur les directions de la rosace (N, NE, SE, S, SO, NO). Les hexagones du
    globe ne sont jamais tout à fait alignés sur le nord : l'écart est d'au plus 30°."""
    est, nord = repere_local(g.positions[centre])
    somme_cos = somme_sin = 0.0
    for v in g.voisins[centre]:
        q = g.positions[v]
        a = math.atan2(produit(q, nord), produit(q, est)) - math.pi / 6
        somme_cos += math.cos(6 * a)
        somme_sin += math.sin(6 * a)
    return math.atan2(somme_sin, somme_cos) / 6


def _projection(g, centre, echelle):
    est, nord = repere_local(g.positions[centre])
    rotation = alignement(g, centre)
    c, s = math.cos(rotation), math.sin(rotation)

    def plan(p):
        x, y = produit(p, est), produit(p, nord)
        # Rotation de la vue, puis y vers le bas (repère du dessin).
        return (round((x * c + y * s) * echelle, 2), round(-(-x * s + y * c) * echelle, 2))

    return plan


DIRECTIONS = [  # (code, nom, angle en degrés depuis l'est, sens trigonométrique)
    ("no", "Nord-ouest", 150), ("n", "Nord", 90), ("ne", "Nord-est", 30),
    ("so", "Sud-ouest", -150), ("s", "Sud", -90), ("se", "Sud-est", -30),
]


def _ecart_angle(a, b):
    return abs((a - b + 180) % 360 - 180)


def rosace(g, case, plan):
    """Associe chaque case voisine à une direction de la rosace (la plus proche, sans doublon)."""
    import itertools

    cx, cy = plan(g.positions[case])
    angles = {}
    for v in g.voisins[case]:
        x, y = plan(g.positions[v])
        angles[v] = math.degrees(math.atan2(cy - y, x - cx))  # y du dessin vers le bas
    voisins = list(angles)
    meilleur = min(
        itertools.permutations(range(len(DIRECTIONS)), len(voisins)),
        key=lambda perm: sum(_ecart_angle(angles[v], DIRECTIONS[d][2]) for v, d in zip(voisins, perm)),
    )
    return {DIRECTIONS[d][0]: v for v, d in zip(voisins, meilleur)}


def vue_locale(personnage, rayon=RAYON_VUE + 4, echelle=1000):
    """Cases autour du personnage, projetées sur un plan pour le dessin (coordonnées cachées)."""
    from comptes.models import Personnage

    case = personnage.case
    partie = case.partie
    g = globe(partie.n)
    plan = _projection(g, case.indice, echelle)
    centre = plan(g.positions[case.indice])
    pas = math.dist(centre, plan(g.positions[g.voisins[case.indice][0]]))
    # On garde les cases qui touchent le cercle du champ de vision (distance réelle sur le
    # dessin, et non en pas : près d'un pentagone, les deux diffèrent).
    proches = {i: d for i, d in g.distances(case.indice, limite=rayon).items()
               if math.dist(centre, plan(g.positions[i])) <= (RAYON_CERCLE + 1) * pas}
    infos = {i: (t, s, r, v) for i, t, s, r, v in partie.cases.filter(indice__in=proches)
             .values_list("indice", "terrain", "sous_terrain", "routes", "ville")}
    occupants = {}
    for nom, indice in (Personnage.objects.filter(case__partie=partie, case__indice__in=proches)
                        .exclude(pk=personnage.pk).values_list("nom", "case__indice")):
        occupants.setdefault(indice, []).append(nom)
    points = {i: plan(g.positions[i]) for i in proches}

    sols, routes, villes = {}, [], {}
    for indice in proches:
        terrain, sous, liens, ville = infos[indice]
        coins = [plan(p) for p in contour(g, indice)]
        trace = "M" + " L".join(f"{x},{y}" for x, y in coins) + "Z"
        # Toutes les cases d'un même terrain forment un seul tracé : pas de liseré entre elles.
        sols.setdefault(sous or terrain, []).append(trace)
        if ville:
            villes.setdefault(ville, []).append((trace, coins))
        cx, cy = points[indice]
        for v in liens:
            if v in points and indice < v:
                routes.append((cx, cy, *points[v]))
    autres = [{"x": points[i][0], "y": round(points[i][1] + 0.25 * pas, 2), "noms": ", ".join(n)}
              for i, n in occupants.items()]
    # Monstres visibles : une image par case (le plus fort s'il y en a plusieurs).
    monstres_vus, ici = {}, []
    for msc in (MonstreSurCarte.objects.filter(case__partie=partie, case__indice__in=proches)
                .select_related("monstre", "case").order_by("monstre__niveau")):
        i = msc.case.indice
        monstres_vus[i] = msc
        if i == case.indice:
            ici.append({"id": msc.pk, "nom": msc.monstre.nom, "niveau": msc.monstre.niveau,
                        "image": image_du_monstre(msc.monstre), "etat": etat_de_sante(msc.hp, msc.monstre.hp),
                        "description": msc.monstre.description})
    taille_monstre = round(0.8 * pas, 2)
    monstres = [{"x": round(points[i][0] - taille_monstre / 2, 2), "y": round(points[i][1] - taille_monstre / 2, 2),
                 "image": image_du_monstre(m.monstre), "nom": f"{m.monstre.nom} (niveau {m.monstre.niveau})"}
                for i, m in monstres_vus.items()]

    capitales = []
    for race, morceaux in villes.items():
        xs = [x for _, coins in morceaux for x, _ in coins]
        ys = [y for _, coins in morceaux for _, y in coins]
        capitales.append({
            "race": race, "nom": RACES[race].nom, "trace": " ".join(m for m, _ in morceaux),
            "x": round(min(xs), 2), "y": round(min(ys), 2),
            "l": round(max(xs) - min(xs), 2), "h": round(max(ys) - min(ys), 2),
        })

    directions = []
    cibles = rosace(g, case.indice, plan)
    terrains_voisins = dict(partie.cases.filter(indice__in=cibles.values()).values_list("indice", "terrain"))
    for code, nom, _ in DIRECTIONS:
        v = cibles.get(code)
        terrain = terrains_voisins.get(v)
        cout = cout_deplacement(terrain, personnage.race, multiplicateur_deplacement(personnage)) if terrain else None
        directions.append({
            "code": code, "nom": nom, "indice": v, "cout": cout,
            "url": reverse("carte:aller", args=[v]) if v is not None else None,
            "terrain": TERRAINS[terrain][0] if terrain else None,
            "possible": cout is not None and cout <= personnage.pa,
        })

    rayon_cercle = round(RAYON_CERCLE * pas, 2)
    boite = f"{centre[0] - rayon_cercle} {centre[1] - rayon_cercle} {2 * rayon_cercle} {2 * rayon_cercle}"
    terrain_ici, sous_ici, _, ville_ici = infos[case.indice]
    lat, lon = position_sur_globe(g, case.indice)
    return {
        "sols": {t: " ".join(m) for t, m in sols.items()}, "routes": routes,
        "monstres": monstres, "taille_monstre": taille_monstre, "monstres_ici": ici,
        "cercle": {"x": centre[0], "y": centre[1], "r": rayon_cercle}, "capitales": capitales, "autres": autres,
        "directions": directions, "boite": boite, "case": case, "pas": round(pas, 2),
        "moi": {"x": centre[0], "y": round(centre[1] + 0.25 * pas, 2)},
        "rayon_marque": round(pas * 0.17, 2), "largeur_route": round(pas * 0.3, 2), "largeur_paves": round(pas * 0.2, 2),
        "terrains_textures": [t for t in TERRAINS if t != "route"],
        "lieu": (f"Capitale {RACES[ville_ici].nom}" if ville_ici
                 else TERRAINS[sous_ici][0] + " (route)" if sous_ici else TERRAINS[terrain_ici][0]),
        "monde": {"lat": lat, "lon": lon, "partie": partie.pk, "rotation": round(alignement(g, case.indice), 5),
                  "rayon_vue": round(RAYON_CERCLE * _angle_pas(g, case.indice), 5), "capitales": [
            {"nom": RACES[r].nom, "lat": la, "lon": lo, "couleur": COULEURS_RACES[r]}
            for r, c in partie.capitales.items() for la, lo in [position_sur_globe(g, c)]]},
    }


COULEURS_TERRAINS = {
    "plaine": (138, 178, 74), "foret": (52, 104, 40), "desert": (226, 206, 134),
    "glace": (232, 240, 245), "marais": (104, 112, 70), "montagne": (130, 124, 118),
    "terre_maudite": (96, 66, 80), "route": (176, 150, 112), "eau": (54, 118, 180),
}


def planisphere_png(g, carte, largeur=720):
    """Planisphère (projection équirectangulaire) du globe, pour la vue du monde qui tourne.

    Chaque pixel prend la couleur de la case la plus proche, trouvée en marchant de
    voisine en voisine depuis la case du pixel précédent (les pixels voisins tombent
    presque toujours sur la même case ou une case voisine).
    """
    import io

    from PIL import Image

    hauteur = largeur // 2
    pos = g.positions
    couleurs = []
    for c, terrain in enumerate(carte.terrains):
        if c in carte.villes:
            couleurs.append(tuple(int(COULEURS_RACES[carte.villes[c]][k:k + 2], 16) for k in (1, 3, 5)))
        else:
            couleurs.append(COULEURS_TERRAINS[terrain])
    pixels = []
    case = 0
    for j in range(hauteur):
        lat = math.pi / 2 - (j + 0.5) * math.pi / hauteur
        cl, sl = math.cos(lat), math.sin(lat)
        for i in range(largeur):
            lon = (i + 0.5) * 2 * math.pi / largeur - math.pi
            p = (cl * math.cos(lon), cl * math.sin(lon), sl)
            meilleur = produit(pos[case], p)
            while True:
                suivant = max(g.voisins[case], key=lambda v: produit(pos[v], p))
                valeur = produit(pos[suivant], p)
                if valeur <= meilleur:
                    break
                case, meilleur = suivant, valeur
            pixels.append(couleurs[case])
    image = Image.new("RGB", (largeur, hauteur))
    image.putdata(pixels)
    tampon = io.BytesIO()
    image.save(tampon, "PNG", optimize=True)
    return tampon.getvalue()


def etat_de_sante(hp, hp_max):
    """Estimation affichée des PV d'un monstre (la compétence Survie l'affinera, ch. 2.5)."""
    part = hp / hp_max if hp_max else 0
    if part >= 1:
        return "indemne"
    if part > 0.66:
        return "égratigné"
    if part > 0.33:
        return "blessé"
    return "gravement blessé"


def _angle_pas(g, case):
    """Angle (en radians) entre une case et sa voisine."""
    return math.acos(min(1.0, produit(g.positions[case], g.positions[g.voisins[case][0]])))


def position_sur_globe(g, case):
    """Latitude et longitude (en degrés) d'une case, pour orienter la vue du monde."""
    x, y, z = g.positions[case]
    return round(math.degrees(math.asin(z)), 3), round(math.degrees(math.atan2(y, x)), 3)
