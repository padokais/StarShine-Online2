"""Races jouables (livre des règles, ch. 1.1)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Race:
    code: str
    nom: str
    vie: int
    force: int
    dexterite: int
    puissance: int
    volonte: int
    energie: int
    affinite_vie: int
    affinite_element: int
    affinite_mort: int


RACES = {
    r.code: r
    for r in [
        Race("barbare", "Barbare", 16, 18, 11, 10, 10, 11, 4, 4, 4),
        Race("elfebois", "Elfe des bois", 13, 11, 17, 10, 11, 14, 7, 4, 1),
        Race("elfehaut", "Haut elfe", 11, 10, 12, 13, 18, 12, 4, 7, 1),
        Race("humain", "Humain", 13, 12, 13, 12, 13, 13, 4, 5, 3),
        Race("humainnoir", "Corrompu", 12, 13, 12, 13, 12, 14, 3, 5, 4),
        Race("mortvivant", "Mort-vivant", 13, 12, 11, 13, 13, 14, 1, 4, 7),
        Race("nain", "Nain", 18, 17, 13, 7, 13, 9, 6, 3, 1),
        Race("orc", "Orc", 15, 18, 14, 10, 10, 10, 2, 5, 3),
        Race("scavenger", "Scavenger", 13, 11, 16, 12, 12, 12, 4, 4, 4),
        Race("troll", "Troll", 17, 19, 11, 10, 9, 11, 4, 4, 2),
        Race("vampire", "Vampire", 13, 11, 13, 16, 11, 11, 3, 6, 6),
    ]
}

CHOIX_RACES = [(r.code, r.nom) for r in RACES.values()]
