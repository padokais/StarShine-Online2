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
    Partie.objects.update(active=False)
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


def vue_locale(personnage, rayon=4, echelle=1000):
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

    centre = g.positions[case.indice]
    est, nord = repere_local(centre)
    voisins = set(g.voisins[case.indice])

    def plan(p):
        return (round(produit(p, est) * echelle, 2), round(-produit(p, nord) * echelle, 2))

    cases = []
    for indice, distance in proches.items():
        terrain = terrains[indice]
        coins = [plan(p) for p in contour(g, indice)]
        cx, cy = plan(g.positions[indice])
        cout = cout_deplacement(terrain, personnage.race) if indice in voisins else None
        cases.append({
            "indice": indice,
            "terrain": terrain,
            "nom_terrain": TERRAINS[terrain][0],
            "points": " ".join(f"{x},{y}" for x, y in coins),
            "cx": cx, "cy": cy,
            "ici": indice == case.indice,
            "voisine": indice in voisins,
            "cout": cout,
            "accessible": cout is not None and cout <= personnage.pa,
            "occupants": occupants.get(indice, []),
            "capitale": next((RACES[r].nom for r, c in partie.capitales.items() if c == indice), None),
        })
    xs = [float(v.split(",")[0]) for c in cases for v in c["points"].split()]
    ys = [float(v.split(",")[1]) for c in cases for v in c["points"].split()]
    marge = 2
    boite = f"{min(xs) - marge} {min(ys) - marge} {max(xs) - min(xs) + 2 * marge} {max(ys) - min(ys) + 2 * marge}"
    return {"cases": cases, "boite": boite, "case": case, "taille_texte": round(echelle * 0.009, 1)}
