"""Création d'un personnage (livre des règles, ch. 1.2, 1.4 et 12.3)."""

import math
from dataclasses import dataclass

from .races import RACES

PA_MAX = 180
STARS_DEPART = 675  # star_nouveau_joueur des royaumes d'origine
FACTEUR_MANA = 10

COMBATTANT = "combattant"
MAGICIEN = "magicien"
CHOIX_CLASSES = [(COMBATTANT, "Combattant"), (MAGICIEN, "Magicien")]


@dataclass(frozen=True)
class Depart:
    vie: int
    force: int
    dexterite: int
    puissance: int
    volonte: int
    energie: int
    hp_max: int
    mp_max: int
    pa: int
    ecoles_magie: int
    facteur_magie: float


def caracteristiques_de_depart(code_race: str, classe: str) -> Depart:
    """Caractéristiques d'un nouveau personnage.

    Le Combattant gagne +1 en vie, force et dextérité ; le Magicien +1 en
    énergie, volonté et puissance. Le Combattant commence à 0 dans les écoles
    de magie, qu'un grimoire d'initiation débloque (ch. 12.6 A).
    """
    race = RACES[code_race]
    combattant = classe == COMBATTANT
    if not combattant and classe != MAGICIEN:
        raise ValueError(f"classe inconnue : {classe}")
    vie = race.vie + combattant
    energie = race.energie + (not combattant)
    return Depart(
        vie=vie,
        force=race.force + combattant,
        dexterite=race.dexterite + combattant,
        puissance=race.puissance + (not combattant),
        volonte=race.volonte + (not combattant),
        energie=energie,
        hp_max=math.floor(math.sqrt(vie) * 75),
        mp_max=energie * FACTEUR_MANA,
        pa=PA_MAX,
        ecoles_magie=0 if combattant else 1,
        facteur_magie=2.0 if combattant else 1.0,
    )
