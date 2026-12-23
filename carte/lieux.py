"""Petites cartes à part : terrain d'entraînement (et plus tard villes et donjons).

Grille hexagonale plate en coordonnées axiales (q, r), hexagones « à plat » :
les 6 voisins tombent exactement sur les directions de la rosace.
"""

import math

from regles.deplacement import EAU, FORET, MARAIS, PLAINE, ROUTE

# Direction de la rosace → déplacement axial.
DIRECTIONS_PLATES = {
    "n": (0, -1), "ne": (1, -1), "se": (1, 0),
    "s": (0, 1), "so": (-1, 1), "no": (-1, 0),
}
PAS = 20  # distance entre deux centres de cases, en unités du dessin


def distance(a, b):
    dq, dr = a[0] - b[0], a[1] - b[1]
    return max(abs(dq), abs(dr), abs(dq + dr))


def cases_du_disque(rayon):
    return [(q, r) for q in range(-rayon, rayon + 1) for r in range(-rayon, rayon + 1)
            if distance((q, r), (0, 0)) <= rayon]


def centre(q, r):
    taille = PAS / math.sqrt(3)
    return (round(taille * 1.5 * q, 2), round(taille * math.sqrt(3) * (r + q / 2), 2))


def coins(q, r):
    taille = PAS / math.sqrt(3)
    x, y = centre(q, r)
    return [(round(x + taille * math.cos(math.radians(60 * k)), 2),
             round(y + taille * math.sin(math.radians(60 * k)), 2)) for k in range(6)]


def cle(q, r):
    return f"{q},{r}"


def plan_entrainement(rayon=6):
    """Le terrain d'entraînement : une route nord-sud, une forêt au nord-est, un étang à
    l'ouest, un marais au sud-est. Le poteau d'entraînement est au bout de la route, au nord ;
    la porte du camp au sud."""
    terrains = {}
    for q, r in cases_du_disque(rayon):
        if q == 0:
            t = ROUTE
        elif q >= 2 and r <= -1:
            t = FORET
        elif q <= -3 and 0 <= r <= 2:
            t = EAU
        elif q >= 3 and r >= 0:
            t = MARAIS
        else:
            t = PLAINE
        terrains[cle(q, r)] = t
    points = {
        "depart": [0, 4], "instructeur": [1, 1], "soigneur": [-2, 2], "intendant": [-1, 4],
        "poteau": [0, -rayon], "porte": [0, rayon],
    }
    return terrains, points
