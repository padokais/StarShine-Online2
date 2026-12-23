"""Génération d'une carte à chaque partie (ch. 9.5 et 9.6).

Tout dépend d'une graine : la même graine redonne la même carte.

1. Relief, humidité, température et « malédiction » : sommes d'ondes aléatoires
   sur la sphère.
2. Eau : pas d'océan. Chacun des 12 pentagones est au fond d'un lac de taille
   variable, et d'autres lacs sont semés dans les terres : 6,5 % d'eau en tout,
   comme l'ancienne carte. Les donjons sont sur une carte à part.
3. Terrains, dans les proportions de l'ancienne carte (9.1).
4. Capitales des races tirées : sur le plus grand continent, le plus loin
   possible les unes des autres, avec le terrain favori de la race à proximité.
5. Routes : chemins les moins coûteux entre capitales.
6. Contrôle d'équilibre : les terres utiles autour de chaque capitale ne doivent
   pas s'écarter de plus de ±10 % ; sinon on recommence avec la graine suivante.
"""

import heapq
import math
import random
from dataclasses import dataclass, field

from regles.deplacement import (
    DESERT, EAU, FORET, GLACE, MARAIS, MONTAGNE, PLAINE, ROUTE, TERRAIN_FAVORI, TERRE_MAUDITE,
    TERRAINS,
)

from .globe import Globe, normaliser, produit, repere_local

# Parts de la carte, d'après l'ancienne carte (9.1), routes mises à part.
PARTS = {EAU: 6.5, MONTAGNE: 16, GLACE: 6, DESERT: 5.5, MARAIS: 5, FORET: 12.5, TERRE_MAUDITE: 7.6}
LAC_PENTAGONE = (8, 60)  # nombre de cases d'un lac autour d'un pentagone (min, max)
RAYON_FAVORI = 6
CASES_FAVORIES_MIN = 15
RAYON_EQUILIBRE = 12
ECART_EQUILIBRE = 0.10
ESSAIS_MAX = 20
PLACEMENTS_PAR_CARTE = 30


@dataclass
class Carte:
    graine: int
    terrains: list[str]
    capitales: dict[str, int]
    essais: int = 1
    equilibre: dict[str, int] = field(default_factory=dict)
    sous_terrains: dict[int, str] = field(default_factory=dict)  # terrain sous une route ou une ville
    routes: dict[int, set[int]] = field(default_factory=dict)  # tracé : case → cases voisines reliées
    villes: dict[int, str] = field(default_factory=dict)  # case → race, pour les 7 cases de chaque capitale


def _champ(rng: random.Random, frequence: float, octaves: int):
    ondes = []
    amplitude = 1.0
    for _ in range(octaves):
        for _ in range(6):
            direction = normaliser((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))
            ondes.append((direction, frequence, rng.uniform(0, 2 * math.pi), amplitude))
        frequence *= 2
        amplitude /= 2

    def valeur(p):
        return sum(a * math.sin(f * produit(d, p) + phi) for d, f, phi, a in ondes)

    return valeur


def _rangs(cases, cle):
    """Cases triées de la plus haute à la plus basse valeur."""
    return sorted(cases, key=cle, reverse=True)


def _terrains(globe: Globe, rng: random.Random) -> list[str]:
    # Fréquences : 1 = taille du globe. Plus elles sont hautes, plus le paysage est morcelé.
    relief = _champ(rng, 5.0, 5)
    humidite = _champ(rng, 6.0, 4)
    malediction = _champ(rng, 7.0, 3)
    lacs = _champ(rng, 9.0, 3)
    climat = _champ(rng, 4.0, 3)
    pos = globe.positions

    altitude = [relief(p) for p in pos]
    lac = [lacs(p) for p in pos]
    terrains = [PLAINE] * globe.taille

    # Un lac autour de chaque pentagone : on fait croître une tache depuis le
    # pentagone, en privilégiant les cases où le champ « lacs » est fort.
    for pentagone in (c for c in range(globe.taille) if globe.est_pentagone(c)):
        taille = rng.randint(*LAC_PENTAGONE)
        tache, bord = {pentagone}, {v: lac[v] for v in globe.voisins[pentagone]}
        while len(tache) < taille:
            c = max(bord, key=lambda v: bord[v] + rng.random())
            del bord[c]
            tache.add(c)
            bord.update({v: lac[v] for v in globe.voisins[c] if v not in tache})
        for c in tache:
            terrains[c] = EAU
    terres = {c for c in range(globe.taille) if terrains[c] != EAU}
    total = globe.taille
    deja = {EAU: total - len(terres)}

    def prendre(terrain, cle):
        nombre = max(0, round(PARTS[terrain] / 100 * total) - deja.get(terrain, 0))
        for c in _rangs(terres, cle)[:nombre]:
            terrains[c] = terrain
            terres.discard(c)

    hum = [humidite(p) for p in pos]
    prendre(EAU, lambda c: lac[c] - 0.5 * altitude[c])
    prendre(MONTAGNE, lambda c: altitude[c])
    # Le froid et la chaleur suivent la latitude, perturbée pour éviter des bandes droites.
    clim = [climat(p) for p in pos]
    prendre(GLACE, lambda c: abs(pos[c][2]) + 0.35 * clim[c])
    prendre(DESERT, lambda c: (1 - abs(pos[c][2])) - 0.35 * clim[c] - 0.3 * hum[c])
    prendre(MARAIS, lambda c: hum[c] - altitude[c])
    prendre(FORET, lambda c: hum[c])
    prendre(TERRE_MAUDITE, lambda c: malediction(pos[c]))
    return terrains


def _plus_grand_continent(globe: Globe, terrains: list[str]) -> set[int]:
    vus, meilleur = set(), set()
    for depart in range(globe.taille):
        if depart in vus or terrains[depart] == EAU:
            continue
        zone, pile = {depart}, [depart]
        while pile:
            c = pile.pop()
            for v in globe.voisins[c]:
                if v not in zone and terrains[v] != EAU:
                    zone.add(v)
                    pile.append(v)
        vus |= zone
        if len(zone) > len(meilleur):
            meilleur = zone
    return meilleur


def _distances_terrestres(globe, terrains, depart):
    dist, file = {depart: 0}, [depart]
    for c in file:
        for v in globe.voisins[c]:
            if v not in dist and terrains[v] != EAU:
                dist[v] = dist[c] + 1
                file.append(v)
    return dist


def _sites(globe, terrains, rng, echantillon=600):
    """Emplacements possibles pour une capitale : sur le plus grand continent, pas au
    bord de l'eau, et parmi les plus riches en terres utiles alentour (moitié haute)."""
    continent = _plus_grand_continent(globe, terrains)
    candidates = [c for c in continent if terrains[c] in (PLAINE, FORET, DESERT, GLACE, MARAIS, TERRE_MAUDITE)
                  and all(terrains[v] != EAU for v in globe.voisins[c])]
    candidates = rng.sample(candidates, min(echantillon, len(candidates)))
    # La ville occupe les cases jusqu'à 3 pas : aucune ne doit être de l'eau.
    candidates = [c for c in candidates
                  if all(terrains[v] != EAU for v in globe.distances(c, limite=3))]
    richesse = {c: _utiles_autour(globe, terrains, c) for c in candidates}
    seuil = sorted(richesse.values())[len(richesse) // 2]
    return [c for c in candidates if richesse[c] >= seuil]


def _capitales(globe, terrains, races, rng, sites):
    choisies = [rng.choice(sites)]
    eloignement = _distances_terrestres(globe, terrains, choisies[0])
    while len(choisies) < len(races):
        suivante = max(sites, key=lambda c: eloignement.get(c, 0))
        choisies.append(suivante)
        nouvelles = _distances_terrestres(globe, terrains, suivante)
        eloignement = {c: min(d, nouvelles.get(c, d)) for c, d in eloignement.items()}
    rng.shuffle(choisies)
    return dict(zip(races, choisies))


def _terrain_favori_proche(globe, terrains, capitales):
    for race, capitale in capitales.items():
        favori = TERRAIN_FAVORI.get(race)
        if not favori:
            continue
        proches = globe.distances(capitale, limite=RAYON_FAVORI)
        manque = CASES_FAVORIES_MIN - sum(terrains[c] == favori for c in proches)
        for c in sorted(proches, key=proches.get):
            if manque <= 0:
                break
            if proches[c] >= 2 and terrains[c] == PLAINE:
                terrains[c] = favori
                manque -= 1


TAILLE_VILLE = 14  # rangées de 2, 3, 4, 3 et 2 cases
ROUTES_PAR_CAPITALE = 2
ECART_ACCES = 10  # une seconde route ne réutilise aucune route existante à moins de 10 cases de la ville


def _villes(globe, terrains, capitales):
    """Une capitale occupe 14 cases (rangées de 2, 3, 4, 3, 2) : les 14 cases les plus proches
    du milieu entre sa case et sa voisine de l'est. On y circule comme sur une route."""
    villes, sous = {}, {}
    for race, centre in capitales.items():
        p = globe.positions[centre]
        est, _ = repere_local(p)
        voisine_est = max(globe.voisins[centre], key=lambda v: produit(globe.positions[v], est))
        q = globe.positions[voisine_est]
        milieu = normaliser((p[0] + q[0], p[1] + q[1], p[2] + q[2]))
        proches = globe.distances(centre, limite=3)
        for c in sorted(proches, key=lambda c: -produit(globe.positions[c], milieu))[:TAILLE_VILLE]:
            villes[c] = race
            sous[c] = terrains[c]
            terrains[c] = ROUTE
    return villes, sous


def _chemin(globe, terrains, departs, arrivee, interdites=frozenset()):
    """Chemin le moins coûteux des cases `departs` vers une case où `arrivee(case)` est vrai.
    Les routes existantes coûtent 1, ce qui fait se rejoindre les chemins."""
    precedent = {d: None for d in departs}
    cout = {d: 0 for d in departs}
    file = [(0, d) for d in departs]
    while file:
        d, c = heapq.heappop(file)
        if d > cout[c]:
            continue
        if arrivee(c):
            chemin = [c]
            while precedent[chemin[-1]] is not None:
                chemin.append(precedent[chemin[-1]])
            return chemin
        for v in globe.voisins[c]:
            pas = TERRAINS[terrains[v]][1]
            if pas is None or v in interdites:
                continue
            nd = d + (1 if terrains[v] == ROUTE else pas)
            if nd < cout.get(v, math.inf):
                cout[v], precedent[v] = nd, c
                heapq.heappush(file, (nd, v))
    return None


def _tracer(chemin, terrains, sous, trace):
    for a, b in zip(chemin, chemin[1:]):
        trace.setdefault(a, set()).add(b)
        trace.setdefault(b, set()).add(a)
    for c in chemin:
        if terrains[c] != ROUTE:
            sous[c] = terrains[c]
            terrains[c] = ROUTE


def _sorties(trace, zone):
    """Nombre de routes qui quittent la ville."""
    return sum(1 for c in zone for v in trace.get(c, ()) if v not in zone)


def _routes(globe, terrains, capitales, sous, villes):
    """Relie toutes les capitales entre elles, puis garantit au moins deux routes d'accès à
    chaque capitale. Renvoie le tracé (case → voisines reliées)."""
    trace: dict[int, set[int]] = {}
    zones = {race: {c for c, r in villes.items() if r == race} for race in capitales}
    races = list(capitales)
    for i, a in enumerate(races):
        for b in races[i + 1:]:
            chemin = _chemin(globe, terrains, [capitales[a]], lambda c, b=b: c == capitales[b])
            if chemin:
                _tracer(chemin, terrains, sous, trace)
    for race in races:
        zone = zones[race]
        if _sorties(trace, zone) >= ROUTES_PAR_CAPITALE:
            continue
        # Seconde route : elle part de la ville sans emprunter les routes proches, et
        # rejoint une autre capitale ou une route éloignée.
        pres = globe.distances(capitales[race], limite=ECART_ACCES)
        # Ni les routes proches, ni les cases qui les bordent : la seconde route doit
        # partir dans une autre direction, pas longer la première.
        proches = {c for c in trace if c in pres and c not in zone}
        interdites = proches | {v for c in proches for v in globe.voisins[c] if v not in zone}
        autres = {c for r, z in zones.items() if r != race for c in z}
        chemin = _chemin(globe, terrains, sorted(zone),
                         lambda c: c in autres or (c in trace and c not in pres), interdites)
        if chemin:
            _tracer(chemin, terrains, sous, trace)
    _sans_triangle(trace)
    return trace


def _sans_triangle(trace):
    """Retire un côté de chaque triangle du tracé (deux chemins côte à côte) : les deux autres
    côtés relient toujours les mêmes cases, et le dessin n'a plus de triangle."""
    modifie = True
    while modifie:
        modifie = False
        for a in list(trace):
            for b in list(trace.get(a, ())):
                communs = trace[a] & trace[b]
                if communs:
                    trace[a].discard(b)
                    trace[b].discard(a)
                    modifie = True
                    break


def _utiles_autour(globe, terrains, case):
    proches = globe.distances(case, limite=RAYON_EQUILIBRE)
    return sum(terrains[c] not in (EAU, MONTAGNE) for c in proches)


def _equilibre(globe, terrains, capitales):
    return {race: _utiles_autour(globe, terrains, c) for race, c in capitales.items()}


def _ecart(utiles):
    moyenne = sum(utiles.values()) / len(utiles)
    return max(abs(u - moyenne) for u in utiles.values()) / moyenne


def generer(globe: Globe, races: list[str], graine: int) -> Carte:
    """Une carte équilibrée. Pour chaque relief, on essaie plusieurs placements de
    capitales ; si aucun n'est équilibré, on passe à la graine suivante."""
    for essai in range(ESSAIS_MAX):
        rng = random.Random(graine + essai)
        relief = _terrains(globe, rng)
        sites = _sites(globe, relief, rng)
        meilleure = None
        for _ in range(PLACEMENTS_PAR_CARTE):
            terrains = list(relief)
            capitales = _capitales(globe, terrains, races, rng, sites)
            _terrain_favori_proche(globe, terrains, capitales)
            utiles = _equilibre(globe, terrains, capitales)
            if meilleure is None or _ecart(utiles) < _ecart(meilleure[2]):
                meilleure = (terrains, capitales, utiles)
            if _ecart(utiles) <= ECART_EQUILIBRE:
                break
        terrains, capitales, utiles = meilleure
        if _ecart(utiles) <= ECART_EQUILIBRE:
            villes, sous = _villes(globe, terrains, capitales)
            routes = _routes(globe, terrains, capitales, sous, villes)
            # Une route peut avoir remplacé une case du terrain favori : on complète.
            _terrain_favori_proche(globe, terrains, capitales)
            return Carte(graine + essai, terrains, capitales, essai + 1, utiles, sous, routes, villes)
    raise RuntimeError(f"Aucune carte équilibrée en {ESSAIS_MAX} essais depuis la graine {graine}")
