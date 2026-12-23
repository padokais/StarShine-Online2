"""Coût des déplacements (ch. 1.5 et 9.2) et récupération des PA (ch. 1.4)."""

import math

PLAINE, FORET, DESERT, GLACE = "plaine", "foret", "desert", "glace"
MARAIS, MONTAGNE, TERRE_MAUDITE, ROUTE, EAU = "marais", "montagne", "terre_maudite", "route", "eau"

TERRAINS = {
    PLAINE: ("Plaine", 4),
    FORET: ("Forêt", 6),
    DESERT: ("Désert", 5),
    GLACE: ("Glace", 5),
    MARAIS: ("Marais", 5),
    MONTAGNE: ("Montagne", 6),
    TERRE_MAUDITE: ("Terre maudite", 5),
    ROUTE: ("Route", 2),
    EAU: ("Eau", None),  # infranchissable
}
CHOIX_TERRAINS = [(code, nom) for code, (nom, _) in TERRAINS.items()]

TERRAIN_FAVORI = {
    "barbare": GLACE,
    "elfebois": FORET,
    "mortvivant": MARAIS,
    "nain": MONTAGNE,
    "scavenger": DESERT,
    "vampire": TERRE_MAUDITE,
}

COUT_MINIMUM = 2
SECONDES_PAR_PA = 10 * 60
PA_MAX = 180


def cout_deplacement(terrain: str, race: str, multiplicateur: float = 1.0) -> int | None:
    """PA pour entrer sur une case, ou None si elle est infranchissable.

    Ordre du ch. 9.2 : −1 sur le terrain favori de la race, puis les
    multiplicateurs (malus de résurrection, maladies…), arrondi vers le bas,
    minimum 2. Le −1 sur son propre royaume viendra avec le territoire (ch. 4).
    """
    base = TERRAINS[terrain][1]
    if base is None:
        return None
    if TERRAIN_FAVORI.get(race) == terrain:
        base -= 1
    return max(COUT_MINIMUM, math.floor(base * multiplicateur))


def pa_recuperes(pa: int, secondes_ecoulees: float) -> tuple[int, float]:
    """Nouveaux PA et secondes non encore converties en PA (+1 PA toutes les 10 min)."""
    gagnes = int(secondes_ecoulees // SECONDES_PAR_PA)
    reste = secondes_ecoulees - gagnes * SECONDES_PAR_PA
    if pa + gagnes >= PA_MAX:
        return PA_MAX, 0.0
    return pa + gagnes, reste
