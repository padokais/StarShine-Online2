"""Grille géodésique : un globe pavé d'hexagones et de 12 pentagones (ch. 9.6).

On subdivise chaque face d'un icosaèdre en n² petits triangles ; les sommets
obtenus, ramenés sur la sphère, sont les centres des cases. Il y en a
10 n² + 2 : 12 pentagones (les sommets de l'icosaèdre, 5 voisins) et des
hexagones (6 voisins). La distance entre deux cases est le nombre de pas.
"""

import math
from collections import deque
from dataclasses import dataclass

Vecteur = tuple[float, float, float]


def normaliser(v: Vecteur) -> Vecteur:
    n = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
    return (v[0] / n, v[1] / n, v[2] / n)


def _icosaedre():
    t = (1 + math.sqrt(5)) / 2
    sommets = [normaliser(v) for v in [
        (-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0),
        (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
        (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1),
    ]]
    faces = [
        (0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
        (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
        (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
        (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1),
    ]
    return sommets, faces


@dataclass
class Globe:
    n: int
    positions: list[Vecteur]
    voisins: list[list[int]]

    @property
    def taille(self) -> int:
        return len(self.positions)

    def est_pentagone(self, case: int) -> bool:
        return len(self.voisins[case]) == 5

    def distances(self, depart: int, limite: int | None = None) -> dict[int, int]:
        """Nombre de pas depuis `depart` (parcours en largeur)."""
        dist = {depart: 0}
        file = deque([depart])
        while file:
            c = file.popleft()
            if limite is not None and dist[c] >= limite:
                continue
            for v in self.voisins[c]:
                if v not in dist:
                    dist[v] = dist[c] + 1
                    file.append(v)
        return dist


def construire(n: int) -> Globe:
    sommets, faces = _icosaedre()
    index: dict[tuple, int] = {}
    positions: list[Vecteur] = []
    voisins: list[set[int]] = []

    # Un point d'une arête est partagé par deux faces : on l'identifie par ses
    # coordonnées entières (somme pondérée des sommets d'origine), qui ne
    # dépendent pas de la face.
    def point(poids: dict[int, int]) -> int:
        cle = tuple(sorted((s, p) for s, p in poids.items() if p))
        if cle not in index:
            x = sum(sommets[s][0] * p for s, p in cle)
            y = sum(sommets[s][1] * p for s, p in cle)
            z = sum(sommets[s][2] * p for s, p in cle)
            index[cle] = len(positions)
            positions.append(normaliser((x, y, z)))
            voisins.append(set())
        return index[cle]

    def relier(a, b):
        voisins[a].add(b)
        voisins[b].add(a)

    for a, b, c in faces:
        grille = {}
        for i in range(n + 1):
            for j in range(n + 1 - i):
                grille[i, j] = point({a: n - i - j, b: i, c: j})
        for i in range(n + 1):
            for j in range(n + 1 - i):
                if i + 1 + j <= n:
                    relier(grille[i, j], grille[i + 1, j])
                    relier(grille[i, j], grille[i, j + 1])
                    relier(grille[i + 1, j], grille[i, j + 1])

    return Globe(n=n, positions=positions, voisins=[sorted(v) for v in voisins])


def contour(globe: Globe, case: int) -> list[Vecteur]:
    """Sommets du polygone d'une case, dans l'ordre (centres des triangles voisins)."""
    p = globe.positions[case]
    est, nord = repere_local(p)
    voisins = sorted(
        globe.voisins[case],
        key=lambda v: math.atan2(produit(globe.positions[v], nord), produit(globe.positions[v], est)),
    )
    coins = []
    for k, v in enumerate(voisins):
        w = voisins[(k + 1) % len(voisins)]
        q, r = globe.positions[v], globe.positions[w]
        coins.append(normaliser((p[0] + q[0] + r[0], p[1] + q[1] + r[1], p[2] + q[2] + r[2])))
    return coins


def produit(u: Vecteur, v: Vecteur) -> float:
    return u[0] * v[0] + u[1] * v[1] + u[2] * v[2]


def repere_local(p: Vecteur) -> tuple[Vecteur, Vecteur]:
    """Vecteurs « est » et « nord » du plan tangent en p (pour dessiner la carte locale)."""
    axe = (0.0, 0.0, 1.0) if abs(p[2]) < 0.999 else (0.0, 1.0, 0.0)
    est = normaliser((axe[1] * p[2] - axe[2] * p[1], axe[2] * p[0] - axe[0] * p[2], axe[0] * p[1] - axe[1] * p[0]))
    nord = (p[1] * est[2] - p[2] * est[1], p[2] * est[0] - p[0] * est[2], p[0] * est[1] - p[1] * est[0])
    return est, nord
