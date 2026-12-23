"""Apparition des monstres sur la carte (ch. 11.2).

Règles de cette version :
- Niveau d'une zone : plus on s'éloigne des capitales, plus les monstres sont forts.
  `niveau de la zone = 1 + distance à la capitale la plus proche / PAS_PAR_NIVEAU`.
  Un monstre peut apparaître si son niveau est à ±ECART_NIVEAU de celui de la zone.
  (L'ancienne carte fixait ces zones à la main ; la carte étant générée, on les déduit
  de la distance. À valider.)
- Terrain : chaque monstre garde ses terrains d'origine (codes de l'ancienne carte).
- Densité : un monstre pour environ 1 / DENSITE case, hors eau et hors capitales.
- Sont exclus : monstres uniques (boss, PNJ, apparition = 0), monstres cachés, et
  ceux de niveau supérieur à 30 (morceaux de boss, plans).
- Mort naturelle : niveau × 30 jours.

La formule de régulation selon le nombre de joueurs (11.2, proposition A) viendra
avec le passage quotidien, quand il y aura des joueurs.
"""

import random
from datetime import timedelta

from django.utils import timezone

from catalogue.models import Monstre
from regles.deplacement import DESERT, EAU, FORET, GLACE, MARAIS, MONTAGNE, PLAINE, ROUTE, TERRE_MAUDITE

from .models import Case, MonstreSurCarte

# Codes de terrain de l'ancienne carte (fonction type_terrain d'origine).
CODES_TERRAIN = {
    1: PLAINE, 22: PLAINE, 2: FORET, 3: DESERT, 4: GLACE, 24: GLACE, 5: EAU, 6: MONTAGNE,
    23: MONTAGNE, 7: MARAIS, 8: ROUTE, 9: ROUTE, 108: ROUTE, 109: ROUTE, 11: TERRE_MAUDITE,
}
PAS_PAR_NIVEAU = 4
ECART_NIVEAU = 2
NIVEAU_MAX = 30
DENSITE = 0.06


def terrains_du_monstre(monstre) -> set[str]:
    terrains = set()
    for code in (monstre.terrains or "").split(";"):
        if code.strip().isdigit() and int(code) in CODES_TERRAIN:
            terrains.add(CODES_TERRAIN[int(code)])
    return terrains


def monstres_eligibles():
    return [m for m in Monstre.objects.filter(apparition__gt=0, niveau__gte=1, niveau__lte=NIVEAU_MAX)
            if m.origine.get("affiche") != "h" and terrains_du_monstre(m)]


def niveaux_des_zones(globe, partie) -> dict[int, int]:
    """Distance (en pas) à la capitale la plus proche, convertie en niveau de zone."""
    distance = {}
    for capitale in partie.capitales.values():
        for c, d in globe.distances(capitale).items():
            if d < distance.get(c, 10**9):
                distance[c] = d
    return {c: 1 + d // PAS_PAR_NIVEAU for c, d in distance.items()}


def peupler(globe, partie, rng=None, densite=DENSITE) -> int:
    """Place des monstres sur les cases vides jusqu'à la densité voulue. Renvoie le nombre ajouté."""
    rng = rng or random.Random()
    candidats = monstres_eligibles()
    par_terrain = {}
    for m in candidats:
        for t in terrains_du_monstre(m):
            par_terrain.setdefault(t, []).append(m)
    zones = niveaux_des_zones(globe, partie)
    occupees = set(MonstreSurCarte.objects.filter(case__partie=partie).values_list("case__indice", flat=True))
    cases = {c.indice: c for c in partie.cases.exclude(terrain=EAU).filter(ville="")}
    maintenant = timezone.now()
    nouveaux = []
    for indice, case in cases.items():
        if indice in occupees or rng.random() >= densite:
            continue
        terrain = case.sous_terrain or case.terrain
        niveau = zones.get(indice, 1)
        choix = [m for m in par_terrain.get(terrain, ()) if abs(m.niveau - niveau) <= ECART_NIVEAU]
        if not choix:
            # Aucun monstre de ce niveau sur ce terrain : le plus proche en niveau.
            choix = sorted(par_terrain.get(terrain, ()), key=lambda m: abs(m.niveau - niveau))[:3]
        if not choix:
            continue
        m = rng.choice(choix)
        nouveaux.append(MonstreSurCarte(case=case, monstre=m, hp=m.hp,
                                        mort_naturelle=maintenant + timedelta(days=30 * m.niveau)))
    MonstreSurCarte.objects.bulk_create(nouveaux, batch_size=2000)
    return len(nouveaux)
