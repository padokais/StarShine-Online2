"""Combat physique (livre des règles, ch. 2.1 et 2.3).

Notation du livre : D(x) = tirage uniforme entier entre 0 et x.
Cette première version gère l'attaque physique simple. Les scripts de combat, les
sorts, les boucliers et les buffs viendront ensuite (ch. 2.2 et 2.4).
"""

import math
import random
from dataclasses import dataclass, field

ROUNDS = 10
PA_ATTAQUE_MONSTRE = 7
PA_ATTAQUE_JOUEUR = 12


@dataclass
class Combattant:
    nom: str
    hp: int
    hp_max: int
    force: int
    dexterite: int
    melee: int
    esquive: int
    pp: int = 0
    arme_degat: int = 0
    race: str = ""
    niveau: int = 1
    blocage: int = 0
    bouclier: int = 0  # dégâts arrêtés par le bouclier (0 : pas de bouclier)


@dataclass
class Coup:
    auteur: str
    touche: bool
    degats: int = 0
    critique: bool = False
    bloque: bool = False


@dataclass
class Resultat:
    coups: list[Coup] = field(default_factory=list)
    attaques: dict[str, int] = field(default_factory=dict)  # attaques portées, par camp
    esquives: dict[str, int] = field(default_factory=dict)  # attaques subies, par camp
    blocages: dict[str, int] = field(default_factory=dict)  # tentatives de blocage, par camp
    degats_infliges: dict[str, int] = field(default_factory=dict)

    def mort(self, combattant):
        return combattant.hp <= 0


def D(x, rng):
    return rng.randint(0, max(0, int(x)))


def potentiel_toucher(c: Combattant) -> float:
    return c.melee * (1 + c.dexterite ** 2 / 1000)


def potentiel_parer(c: Combattant) -> float:
    p = c.esquive * (1 + c.dexterite ** 2 / 1000)
    if c.race == "elfebois":
        p *= 1.10  # bug B6 corrigé : +10 % comme annoncé
    return p


def des_de_degats(points: int) -> list[int]:
    """Décompose un potentiel de dégâts en dés (ch. 2.3) : 2 points = d2, 3 = d4,
    4 = d6, 5 = d8, 6 = d10, 7 = d12, 11 = d20."""
    cout_de = [(11, 20), (7, 12), (6, 10), (5, 8), (4, 6), (3, 4), (2, 2)]
    des = []
    while points > 1:
        if 8 <= points <= 14:
            cible = math.ceil(points / 2)
            cout, de = next((c, d) for c, d in cout_de if c <= cible)
        else:
            cout, de = next((c, d) for c, d in cout_de if c <= points)
        des.append(de)
        points -= cout
    return des


def reduction_armure(pp: int) -> float:
    return max(0.0, 1 - math.sqrt(max(pp, 0) / 10) / 40)


def chance_critique(c: Combattant) -> float:
    return math.ceil(c.dexterite ** 1.2 * 10) / 10000


def multiplicateur_critique(attaquant: Combattant, defenseur: Combattant) -> float:
    m = 2.1 if attaquant.race == "orc" else 2.0
    if defenseur.race == "troll":
        m /= 1.2
    return m


def potentiel_blocage(c: Combattant) -> float:
    return c.blocage * c.dexterite ** 1.5 / 20


def frapper(actif: Combattant, passif: Combattant, rng: random.Random) -> Coup:
    jet_toucher = D(potentiel_toucher(actif), rng)
    if jet_toucher <= D(potentiel_parer(passif), rng):
        return Coup(actif.nom, touche=False)
    points = math.ceil(actif.force / 3) + actif.arme_degat
    degats = sum(rng.randint(1, de) for de in des_de_degats(points))
    critique = rng.random() < chance_critique(actif)
    if critique:
        degats *= multiplicateur_critique(actif, passif)
    # Bouclier : bloque si le jet de toucher ne dépasse pas D(potentiel de blocage).
    bloque = passif.bouclier > 0 and jet_toucher <= D(potentiel_blocage(passif), rng)
    if bloque:
        degats = max(0, degats - passif.bouclier)
    degats = max(0, round(degats * reduction_armure(passif.pp)))
    passif.hp = max(0, passif.hp - degats)
    return Coup(actif.nom, touche=True, degats=degats, critique=critique, bloque=bloque)


def combattre(attaquant: Combattant, defenseur: Combattant, rng: random.Random | None = None) -> Resultat:
    """Chaque round, l'attaquant frappe puis le défenseur riposte ; arrêt dès qu'un des deux tombe."""
    rng = rng or random.Random()
    rounds = ROUNDS + (1 if "orc" in (attaquant.race, defenseur.race) else 0)
    zero = {attaquant.nom: 0, defenseur.nom: 0}
    r = Resultat(attaques=dict(zero), esquives=dict(zero), blocages=dict(zero), degats_infliges=dict(zero))
    for _ in range(rounds):
        for actif, passif in ((attaquant, defenseur), (defenseur, attaquant)):
            coup = frapper(actif, passif, rng)
            r.coups.append(coup)
            r.attaques[actif.nom] += 1
            r.esquives[passif.nom] += 1
            if coup.touche and passif.bouclier:
                r.blocages[passif.nom] += 1
            r.degats_infliges[actif.nom] += coup.degats
            if passif.hp <= 0:
                return r
    return r
