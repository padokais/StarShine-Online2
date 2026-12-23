"""Le terrain d'entraînement : petite carte à part où commence chaque nouveau personnage
(tutoriel, première partie)."""

import math
import random
from datetime import timedelta

from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from regles.deplacement import EAU, ROUTE, TERRAINS, cout_deplacement
from regles.races import RACES

from . import tutoriel
from .lieux import DIRECTIONS_PLATES, PAS, centre, cle, coins, distance, plan_entrainement
from .models import Lieu, MonstreSurCarte
from .services import DIRECTIONS, DeplacementImpossible, image_du_monstre, mettre_a_jour_pa, multiplicateur_deplacement

RAYON_CAMP = 6
PNJ_DU_CAMP = ("instructeur", "intendant", "soigneur")


def donner_paquetage(perso):
    """L'intendant remet le paquetage de la recrue (une seule fois)."""
    from catalogue.models import Arme, Armure
    from equipement.models import Objet

    for genre, nom in tutoriel.PAQUETAGE:
        modele = (Arme if genre == "arme" else Armure).objects.get(nom=nom)
        Objet.objects.create(proprietaire=perso, **{genre: modele})


def apres_equipement(perso):
    """Le tutoriel avance quand la recrue porte une arme et une armure."""
    if perso.lieu_id is None or tutoriel.ETAPES.get(perso.tuto, ((None,),))[0][0] != "equiper":
        return
    portes = perso.objets.exclude(emplacement="")
    if portes.filter(arme__isnull=False).exists() and portes.filter(armure__isnull=False).exists():
        _verifier_etape(perso, "equiper")
        perso.save(update_fields=["tuto", "tuto_compteur"])


def camp(partie, race):
    """Le camp d'entraînement de la race, créé et peuplé à la première visite."""
    lieu = Lieu.objects.filter(partie=partie, type=Lieu.ENTRAINEMENT, race=race).first()
    terrains, points = plan_entrainement(RAYON_CAMP)
    if lieu is None:
        lieu = Lieu.objects.create(partie=partie, type=Lieu.ENTRAINEMENT, race=race,
                                   nom=tutoriel.CAMPS[race].nom, rayon=RAYON_CAMP,
                                   terrains=terrains, points=points)
    elif set(points) - set(lieu.points):  # camp créé avant l'ajout d'un PNJ
        lieu.points = {**points, **lieu.points}
        lieu.save(update_fields=["points"])
    repeupler(lieu)
    return lieu


def _cases_libres(lieu):
    occupees = {tuple(p) for p in lieu.points.values()}
    return [tuple(map(int, k.split(","))) for k, t in lieu.terrains.items()
            if t not in (EAU, ROUTE) and tuple(map(int, k.split(","))) not in occupees]


def repeupler(lieu, rng=None):
    """Remet des petites bêtes jusqu'au nombre voulu, sur des cases libres au hasard."""
    rng = rng or random.Random()
    betes = tutoriel.assurer_petites_betes()
    manque = tutoriel.BETES_SUR_LE_TERRAIN - lieu.monstres.count()
    libres = _cases_libres(lieu)
    camp_race = tutoriel.CAMPS[lieu.race]
    for _ in range(max(0, manque)):
        m = betes[rng.choice(camp_race.betes)]
        q, r = rng.choice(libres)
        MonstreSurCarte.objects.create(lieu=lieu, lieu_q=q, lieu_r=r, monstre=m, hp=m.hp,
                                       mort_naturelle=timezone.now() + timedelta(days=3650))


def entrer_au_camp(perso, partie):
    """Un nouveau personnage commence au terrain d'entraînement de sa race."""
    lieu = camp(partie, perso.race)
    perso.lieu = lieu
    perso.lieu_q, perso.lieu_r = lieu.points["depart"]
    perso.tuto = tutoriel.PREMIERE_ETAPE
    perso.tuto_compteur = 0


def _position(perso):
    return (perso.lieu_q, perso.lieu_r)


def _avancer(perso):
    perso.tuto += 1
    perso.tuto_compteur = 0


def _verifier_etape(perso, evenement, valeur=None):
    """Fait avancer le tutoriel si l'événement remplit la condition de l'étape en cours."""
    etape = tutoriel.ETAPES.get(perso.tuto)
    if etape is None:
        return
    condition = etape[0]
    if evenement == "vaincre" and condition[0] == "vaincre":
        perso.tuto_compteur += 1
        if perso.tuto_compteur >= condition[1]:
            _avancer(perso)
    elif condition[0] == evenement and (condition[1] == valeur or evenement == "equiper"):
        _avancer(perso)


def apres_victoire(perso, msc):
    """Une bête du camp est vaincue : le tutoriel avance et une autre apparaît."""
    _verifier_etape(perso, "vaincre")
    repeupler(msc.lieu)


@transaction.atomic
def faire_un_pas(personnage, direction):
    from comptes.models import Personnage

    perso = Personnage.objects.select_for_update().select_related("lieu").get(pk=personnage.pk)
    mettre_a_jour_pa(perso)
    lieu = perso.lieu
    if lieu is None:
        raise DeplacementImpossible("Tu n'es pas dans un lieu.")
    if perso.mort:
        raise DeplacementImpossible("Tu es mort : retourne d'abord à ta capitale.")
    dq, dr = DIRECTIONS_PLATES[direction]
    q, r = perso.lieu_q + dq, perso.lieu_r + dr
    terrain = lieu.terrains.get(cle(q, r))
    if terrain is None:
        raise DeplacementImpossible("C'est la limite du camp.")
    cout = cout_deplacement(terrain, perso.race, multiplicateur_deplacement(perso))
    if cout is None:
        raise DeplacementImpossible("On ne peut pas aller dans l'eau.")
    if perso.pa < cout:
        raise DeplacementImpossible(f"Il faut {cout} PA pour aller là.")
    perso.pa -= cout
    perso.lieu_q, perso.lieu_r = q, r
    for nom, point in lieu.points.items():
        if tuple(point) == (q, r):
            _verifier_etape(perso, "atteindre", nom)
    perso.save()
    return perso


@transaction.atomic
def parler(personnage, pnj):
    from comptes.models import Personnage

    perso = Personnage.objects.select_for_update().select_related("lieu").get(pk=personnage.pk)
    lieu = perso.lieu
    if lieu is None or pnj not in PNJ_DU_CAMP or tuple(lieu.points[pnj]) != _position(perso):
        raise DeplacementImpossible("Il n'y a personne à qui parler ici.")
    if pnj == "soigneur":
        perso.hp, perso.mp = perso.hp_max, perso.mp_max
    if pnj == "intendant" and perso.tuto == 2:
        donner_paquetage(perso)
    _verifier_etape(perso, "parler", pnj)
    perso.save()
    return perso


@transaction.atomic
def sortir(personnage, passer=False):
    """Passer la porte du camp (ou passer le tutoriel) : direction la capitale de sa race."""
    from comptes.models import Personnage

    perso = Personnage.objects.select_for_update().select_related("lieu", "case__partie").get(pk=personnage.pk)
    lieu = perso.lieu
    if lieu is None:
        raise DeplacementImpossible("Tu n'es pas dans un lieu.")
    if not passer and tuple(lieu.points["porte"]) != _position(perso):
        raise DeplacementImpossible("Il faut être devant la porte du camp.")
    if not passer and perso.tuto < tutoriel.DERNIERE_ETAPE:
        raise DeplacementImpossible("La porte est fermée : ton instructeur ne t'a pas encore laissé partir.")
    partie = perso.case.partie
    perso.case = partie.cases.get(indice=partie.capitales[perso.race])
    perso.lieu = None
    perso.tuto = tutoriel.FINI
    perso.save()
    return perso


def vue_lieu(personnage):
    """Contexte de dessin d'un lieu : mêmes clés que la vue du globe."""
    from comptes.models import Personnage

    lieu = personnage.lieu
    camp_race = tutoriel.CAMPS.get(lieu.race)
    ici = _position(personnage)
    sols, routes = {}, []
    for k, terrain in lieu.terrains.items():
        q, r = map(int, k.split(","))
        trace = "M" + " L".join(f"{x},{y}" for x, y in coins(q, r)) + "Z"
        sols.setdefault("plaine" if terrain == ROUTE else terrain, []).append(trace)
        if terrain == ROUTE and lieu.terrains.get(cle(q, r + 1)) == ROUTE:
            routes.append((*centre(q, r), *centre(q, r + 1)))
    pnj = []
    for code in PNJ_DU_CAMP:
        q, r = lieu.points[code]
        x, y = centre(q, r)
        if code == "intendant":
            nom = f"{tutoriel.majuscule(tutoriel.INTENDANT[0])}, {tutoriel.INTENDANT[1]}"
            image = tutoriel.INTENDANT[2] if lieu.race != "vampire" else "intendant_vampire"
        else:
            nom = f"{tutoriel.majuscule(getattr(camp_race, code))}, {getattr(camp_race, 'titre_' + code)}"
            image = getattr(camp_race, "image_" + code)
        pnj.append({"code": code, "nom": nom, "image": f"img/pnj/{image}.png", "x": round(x - 0.45 * PAS, 2),
                    "y": round(y - 0.55 * PAS, 2), "ici": (q, r) == ici})
    reperes = []
    for code, libelle in (("poteau", "Poteau d'entraînement"), ("porte", "Porte du camp")):
        x, y = centre(*lieu.points[code])
        reperes.append({"code": code, "nom": libelle, "x": x, "y": y})

    taille_monstre = round(0.8 * PAS, 2)
    monstres, monstres_ici = [], []
    for msc in lieu.monstres.select_related("monstre"):
        x, y = centre(msc.lieu_q, msc.lieu_r)
        image = image_du_monstre(msc.monstre)
        monstres.append({"x": round(x - taille_monstre / 2, 2), "y": round(y - taille_monstre / 2, 2),
                         "image": image, "nom": f"{msc.monstre.nom} (niveau {msc.monstre.niveau})"})
        if (msc.lieu_q, msc.lieu_r) == ici:
            from .services import etat_de_sante
            monstres_ici.append({"id": msc.pk, "nom": msc.monstre.nom, "niveau": msc.monstre.niveau,
                                 "image": image, "etat": etat_de_sante(msc.hp, msc.monstre.hp),
                                 "description": msc.monstre.description})
    autres = []
    for nom, q, r in (Personnage.objects.filter(lieu=lieu).exclude(pk=personnage.pk)
                      .values_list("nom", "lieu_q", "lieu_r")):
        x, y = centre(q, r)
        autres.append({"x": x, "y": round(y + 0.25 * PAS, 2), "noms": nom})

    directions = []
    for code, nom, _ in DIRECTIONS:
        dq, dr = DIRECTIONS_PLATES[code]
        terrain = lieu.terrains.get(cle(ici[0] + dq, ici[1] + dr))
        cout = (cout_deplacement(terrain, personnage.race, multiplicateur_deplacement(personnage))
                if terrain else None)
        directions.append({"code": code, "nom": nom, "cout": cout,
                           "terrain": TERRAINS[terrain][0] if terrain else None,
                           "possible": cout is not None and cout <= personnage.pa,
                           "url": reverse("carte:pas", args=[code])})

    rayon = round((lieu.rayon + 0.6) * PAS, 2)
    mx, my = centre(*ici)
    terrain_ici = lieu.terrains[cle(*ici)]
    sur_repere = next((rp["nom"] for rp in reperes if (rp["x"], rp["y"]) == centre(*ici)), None)
    return {
        "lieu_actuel": lieu, "a_lieu": camp_race.a_lieu if camp_race else lieu.nom, "sols": {t: " ".join(m) for t, m in sols.items()}, "routes": routes,
        "capitales": [], "monstres": monstres, "taille_monstre": taille_monstre,
        "monstres_ici": monstres_ici, "autres": autres, "pnj": pnj, "reperes": reperes,
        "pnj_ici": [p for p in pnj if p["ici"]], "devant_la_porte": tuple(lieu.points["porte"]) == ici,
        "directions": directions, "boite": f"{-rayon} {-rayon} {2 * rayon} {2 * rayon}",
        "cercle": {"x": 0, "y": 0, "r": rayon}, "pas": PAS,
        "moi": {"x": mx, "y": round(my + 0.25 * PAS, 2)}, "rayon_marque": round(PAS * 0.17, 2),
        "largeur_route": round(PAS * 0.3, 2), "largeur_paves": round(PAS * 0.2, 2),
        "terrains_textures": [t for t in TERRAINS if t != "route"],
        "lieu": f"{lieu.nom} — {sur_repere or TERRAINS[terrain_ici][0]}",
        "tutoriel": tutoriel.textes(personnage, camp_race) if camp_race else None,
        "monde": None,
    }
