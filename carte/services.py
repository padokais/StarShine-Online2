import math
import random
from functools import lru_cache

from django.db import transaction
from django.utils import timezone

from regles.deplacement import TERRAINS, cout_deplacement, pa_recuperes
from regles.races import RACES

from .generation import generer
from .globe import construire, contour, produit, repere_local
from .models import Case, Partie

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
    return partie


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


class DeplacementImpossible(Exception):
    pass


@transaction.atomic
def deplacer(personnage, indice_cible):
    from comptes.models import Personnage

    perso = Personnage.objects.select_for_update().select_related("case__partie").get(pk=personnage.pk)
    mettre_a_jour_pa(perso)
    depart = perso.case
    if depart is None:
        raise DeplacementImpossible("Ton personnage n'est pas sur la carte.")
    g = globe(depart.partie.n)
    if indice_cible not in g.voisins[depart.indice]:
        raise DeplacementImpossible("On ne se déplace que d'une case à la fois.")
    cible = depart.partie.cases.get(indice=indice_cible)
    cout = cout_deplacement(cible.terrain, perso.race)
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
RAYON_MINICARTE = 30


def _projection(g, centre, echelle):
    est, nord = repere_local(g.positions[centre])

    def plan(p):
        return (round(produit(p, est) * echelle, 2), round(-produit(p, nord) * echelle, 2))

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


def vue_locale(personnage, rayon=RAYON_VUE + 2, echelle=1000):
    """Cases autour du personnage, projetées sur un plan pour le dessin (coordonnées cachées)."""
    from comptes.models import Personnage

    case = personnage.case
    partie = case.partie
    g = globe(partie.n)
    proches = g.distances(case.indice, limite=rayon)
    infos = {i: (t, s, r, v) for i, t, s, r, v in partie.cases.filter(indice__in=proches)
             .values_list("indice", "terrain", "sous_terrain", "routes", "ville")}
    occupants = {}
    for nom, indice in (Personnage.objects.filter(case__partie=partie, case__indice__in=proches)
                        .exclude(pk=personnage.pk).values_list("nom", "case__indice")):
        occupants.setdefault(indice, []).append(nom)
    plan = _projection(g, case.indice, echelle)
    centre = plan(g.positions[case.indice])
    pas = math.dist(centre, plan(g.positions[g.voisins[case.indice][0]]))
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
        cout = cout_deplacement(terrain, personnage.race) if terrain else None
        directions.append({
            "code": code, "nom": nom, "indice": v, "cout": cout,
            "terrain": TERRAINS[terrain][0] if terrain else None,
            "possible": cout is not None and cout <= personnage.pa,
        })

    rayon_cercle = round(RAYON_CERCLE * pas, 2)
    boite = f"{centre[0] - rayon_cercle} {centre[1] - rayon_cercle} {2 * rayon_cercle} {2 * rayon_cercle}"
    terrain_ici, sous_ici, _, ville_ici = infos[case.indice]
    lat, lon = position_sur_globe(g, case.indice)
    return {
        "sols": {t: " ".join(m) for t, m in sols.items()}, "routes": routes,
        "cercle": {"x": centre[0], "y": centre[1], "r": rayon_cercle}, "capitales": capitales, "autres": autres,
        "directions": directions, "boite": boite, "case": case, "pas": round(pas, 2),
        "moi": {"x": centre[0], "y": round(centre[1] + 0.25 * pas, 2)},
        "rayon_marque": round(pas * 0.17, 2), "largeur_route": round(pas * 0.3, 2), "largeur_paves": round(pas * 0.2, 2),
        "terrains_textures": [t for t in TERRAINS if t != "route"],
        "lieu": (f"Capitale {RACES[ville_ici].nom}" if ville_ici
                 else TERRAINS[sous_ici][0] + " (route)" if sous_ici else TERRAINS[terrain_ici][0]),
        "monde": {"lat": lat, "lon": lon, "capitales": [
            {"nom": RACES[r].nom, "lat": la, "lon": lo, "couleur": COULEURS_RACES[r]}
            for r, c in partie.capitales.items() for la, lo in [position_sur_globe(g, c)]]},
    }


COULEURS_MINICARTE = {
    "plaine": (138, 178, 74), "foret": (52, 104, 40), "desert": (226, 206, 134),
    "glace": (232, 240, 245), "marais": (104, 112, 70), "montagne": (130, 124, 118),
    "terre_maudite": (96, 66, 80), "route": (176, 150, 112), "eau": (54, 118, 180),
}


def minicarte_png(personnage, rayon=RAYON_MINICARTE, taille=360):
    """Image de la région autour du personnage (sans coordonnées)."""
    import io

    from PIL import Image, ImageDraw

    case = personnage.case
    partie = case.partie
    g = globe(partie.n)
    proches = g.distances(case.indice, limite=rayon)
    terrains = dict(partie.cases.filter(indice__in=proches).values_list("indice", "terrain"))
    plan = _projection(g, case.indice, 1.0)
    points = {i: plan(g.positions[i]) for i in proches}
    etendue = max(max(abs(x), abs(y)) for x, y in points.values()) * 1.04
    sur = 2  # sur-échantillonnage pour lisser les bords
    image = Image.new("RGB", (taille * sur, taille * sur), (24, 20, 16))
    dessin = ImageDraw.Draw(image)

    def pixel(x, y):
        return ((x / etendue + 1) * taille * sur / 2, (y / etendue + 1) * taille * sur / 2)

    for indice in proches:
        coins = [pixel(*plan(p)) for p in contour(g, indice)]
        dessin.polygon(coins, fill=COULEURS_MINICARTE[terrains[indice]])
    # Contour du champ de vision : le cercle de la vue principale.
    pas = math.dist(plan(g.positions[case.indice]), plan(g.positions[g.voisins[case.indice][0]]))
    cx, cy = pixel(0, 0)
    rc = RAYON_CERCLE * pas / etendue * taille * sur / 2
    dessin.ellipse((cx - rc, cy - rc, cx + rc, cy + rc), outline=(255, 255, 255), width=2 * sur)
    r = 5 * sur
    for race, indice in partie.capitales.items():
        if indice in points:
            x, y = pixel(*points[indice])
            dessin.rectangle((x - r, y - r, x + r, y + r), fill=COULEURS_RACES[race], outline=(40, 30, 10), width=sur)
    x, y = pixel(0, 0)
    dessin.ellipse((x - r, y - r, x + r, y + r), fill=(200, 60, 20), outline=(255, 255, 255), width=sur)
    image = image.resize((taille, taille), Image.LANCZOS)
    tampon = io.BytesIO()
    image.save(tampon, "PNG", optimize=True)
    return tampon.getvalue()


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
            couleurs.append(COULEURS_MINICARTE[terrain])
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


def position_sur_globe(g, case):
    """Latitude et longitude (en degrés) d'une case, pour orienter la vue du monde."""
    x, y, z = g.positions[case]
    return round(math.degrees(math.asin(z)), 3), round(math.degrees(math.atan2(y, x)), 3)
