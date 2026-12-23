"""Expérience, niveaux et montée des compétences (ch. 1.6, 3.2, 7.1)."""

import math
import random

TAUX_APPRENTISSAGE = 0.7  # taux global du serveur d'origine
DIFFICULTE_ATTAQUE = 3.2 * 10 / 5  # par round de combat (ch. 2.5)
DIFFICULTE_ESQUIVE = 2.7 * 10 / 5
DIFFICULTE_BLOCAGE = 2.5 * 10 / 5

# Plafond d'une compétence que la classe ne liste pas (ch. 12.2).
PLAFOND_DEFAUT = {
    "melee": 100, "distance": 100, "esquive": 100, "blocage": 100, "incantation": 100,
    "sort_vie": 100, "sort_mort": 100, "sort_element": 100, "dressage": 100,
    "identification": 500, "forge": 500, "alchimie": 500, "architecture": 500, "survie": 500,
}


def xp_pour_niveau_suivant(niveau: int) -> int:
    """XP totale pour atteindre le niveau suivant : n (n + 1) / 2 × 8 000."""
    return niveau * (niveau + 1) // 2 * 8000


def niveau_pour_xp(xp: int, niveau: int = 1) -> int:
    while xp >= xp_pour_niveau_suivant(niveau):
        niveau += 1
    return niveau


def facteur_ecart(delta: int) -> float:
    """XP selon l'écart de niveau (ch. 3, proposition 1) : 3 / (1 + 2 × 4^(−Δ/5))."""
    return 3 / (1 + 2 * 4 ** (-delta / 5))


def tenter_progression(valeur: int, plafond: float, difficulte: float, apprentissage: float,
                       rng: random.Random) -> int:
    """Une utilisation de la compétence : +1 avec la chance du ch. 7.1, jusqu'au plafond.
    Bug K5 corrigé : une compétence à 0 progresse comme une compétence à 1."""
    if valeur >= plafond:
        return valeur
    chance = TAUX_APPRENTISSAGE * apprentissage / (math.sqrt(max(valeur, 1)) * difficulte)
    return valeur + 1 if rng.random() < chance else valeur
