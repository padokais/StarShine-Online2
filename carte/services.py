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
        (Case(partie=partie, indice=i, terrain=t) for i, t in enumerate(carte.terrains)),
        batch_size=2000,
    )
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


RAYON_VUE = 6  # 13 cases de large
RAYON_MINICARTE = 30


def _projection(g, centre, echelle):
    est, nord = repere_local(g.positions[centre])

    def plan(p):
        return (round(produit(p, est) * echelle, 2), round(-produit(p, nord) * echelle, 2))

    return plan


def vue_locale(personnage, rayon=RAYON_VUE, echelle=1000):
    """Cases autour du personnage, projetées sur un plan pour le dessin (coordonnées cachées)."""
    from comptes.models import Personnage

    case = personnage.case
    partie = case.partie
    g = globe(partie.n)
    proches = g.distances(case.indice, limite=rayon)
    terrains = dict(partie.cases.filter(indice__in=proches).values_list("indice", "terrain"))
    occupants = {}
    for nom, indice in (Personnage.objects.filter(case__partie=partie, case__indice__in=proches)
                        .exclude(pk=personnage.pk).values_list("nom", "case__indice")):
        occupants.setdefault(indice, []).append(nom)
    capitales = {c: r for r, c in partie.capitales.items()}
    plan = _projection(g, case.indice, echelle)
    voisins = set(g.voisins[case.indice])
    centre = plan(g.positions[case.indice])
    pas = math.dist(centre, plan(g.positions[g.voisins[case.indice][0]]))

    def relie_route(i):
        return terrains.get(i) == "route" or i in capitales

    cases = []
    for indice, distance in sorted(proches.items(), key=lambda x: x[1], reverse=True):
        terrain = terrains[indice]
        cx, cy = plan(g.positions[indice])
        cout = cout_deplacement(terrain, personnage.race) if indice in voisins else None
        race_capitale = capitales.get(indice)
        troncons = []
        if relie_route(indice):
            for v in g.voisins[indice]:
                if v in terrains and relie_route(v):
                    vx, vy = plan(g.positions[v])
                    troncons.append((round((cx + vx) / 2, 2), round((cy + vy) / 2, 2)))
        cases.append({
            "indice": indice,
            "terrain": terrain,
            "texture": "plaine" if terrain == "route" else terrain,
            "nom_terrain": TERRAINS[terrain][0],
            "points": " ".join(f"{x},{y}" for x, y in map(plan, contour(g, indice))),
            "cx": cx, "cy": cy,
            "ici": indice == case.indice,
            "voisine": indice in voisins,
            "cout": cout,
            "accessible": cout is not None and cout <= personnage.pa,
            "occupants": occupants.get(indice, []),
            "capitale": RACES[race_capitale].nom if race_capitale else None,
            "race_capitale": race_capitale,
            "troncons": troncons,
            # Image 3 × 2 de la capitale, centrée et découpée à la forme de la case.
            "cap_x": round(cx - 0.75 * pas, 2), "cap_y": round(cy - 0.5 * pas, 2),
            "cap_l": round(1.5 * pas, 2), "cap_h": round(pas, 2),
            # Les marqueurs de personnage sont en bas de la case, pour laisser voir le terrain.
            "marque_y": round(cy + 0.25 * pas, 2),
        })
    xs = [float(v.split(",")[0]) for c in cases for v in c["points"].split()]
    ys = [float(v.split(",")[1]) for c in cases for v in c["points"].split()]
    marge = 1
    boite = f"{min(xs) - marge} {min(ys) - marge} {max(xs) - min(xs) + 2 * marge} {max(ys) - min(ys) + 2 * marge}"
    return {
        "cases": cases, "boite": boite, "case": case, "pas": round(pas, 2),
        "taille_texte": round(pas * 0.42, 2), "rayon_marque": round(pas * 0.15, 2), "largeur_route": round(pas * 0.3, 2),
        "terrains_textures": [t for t in TERRAINS if t != "route"],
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
    for indice, d in proches.items():  # contour du champ de vision
        if d == RAYON_VUE:
            dessin.polygon([pixel(*plan(p)) for p in contour(g, indice)], outline=(255, 255, 255), width=sur)
    r = 5 * sur
    for race, indice in partie.capitales.items():
        if indice in points:
            x, y = pixel(*points[indice])
            dessin.rectangle((x - r, y - r, x + r, y + r), fill=(250, 220, 90), outline=(40, 30, 10), width=sur)
    x, y = pixel(0, 0)
    dessin.ellipse((x - r, y - r, x + r, y + r), fill=(200, 60, 20), outline=(255, 255, 255), width=sur)
    image = image.resize((taille, taille), Image.LANCZOS)
    tampon = io.BytesIO()
    image.save(tampon, "PNG", optimize=True)
    return tampon.getvalue()
