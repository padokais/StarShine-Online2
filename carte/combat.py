"""Combat contre un monstre et ses suites (ch. 2, 3.2 et 3.5)."""

import math
import random
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from catalogue.models import Classe, ClassePlafond
from regles.combat import PA_ATTAQUE_MONSTRE, Combattant, combattre
from regles.progression import (
    DIFFICULTE_ATTAQUE, DIFFICULTE_BLOCAGE, DIFFICULTE_ESQUIVE, PLAFOND_DEFAUT, facteur_ecart, niveau_pour_xp,
    tenter_progression,
)

from .models import MonstreSurCarte
from .services import mettre_a_jour_pa

RESURRECTION_PV = 0.20  # en capitale (ch. 3.5)
MAL_DE_RESURRECTION = timedelta(hours=12)


class ActionImpossible(Exception):
    pass


def plafond(perso, competence):
    classe = Classe.objects.filter(nom__iexact=perso.classe).first()
    p = ClassePlafond.objects.filter(classe=classe, competence=competence).first() if classe else None
    return p.valeur if p else PLAFOND_DEFAUT[competence]


def _combattant_perso(perso, equipement):
    return Combattant(nom=perso.nom, hp=perso.hp, hp_max=perso.hp_max, force=perso.force,
                      dexterite=perso.dexterite, melee=getattr(perso, equipement["competence"]),
                      esquive=perso.esquive, pp=equipement["pp"], arme_degat=equipement["degats"],
                      race=perso.race, niveau=perso.niveau, blocage=perso.blocage,
                      bouclier=equipement["bouclier"])


def _combattant_monstre(msc):
    m = msc.monstre
    return Combattant(nom=m.nom, hp=msc.hp, hp_max=m.hp, force=m.force, dexterite=m.dexterite,
                      melee=m.melee, esquive=m.esquive, pp=m.pp, race="", niveau=m.niveau)


@transaction.atomic
def attaquer_monstre(personnage, id_monstre, rng=None):
    from comptes.models import Personnage

    rng = rng or random.Random()
    perso = Personnage.objects.select_for_update().get(pk=personnage.pk)
    mettre_a_jour_pa(perso)
    if perso.mort:
        raise ActionImpossible("Tu es mort.")
    msc = (MonstreSurCarte.objects.select_for_update().select_related("monstre", "case")
           .filter(pk=id_monstre).first())
    if msc is None:
        raise ActionImpossible("Ce monstre est déjà au paradis des monstres.")
    meme_case = (msc.lieu_id == perso.lieu_id and (msc.lieu_q, msc.lieu_r) == (perso.lieu_q, perso.lieu_r)
                 if perso.lieu_id else msc.lieu_id is None and msc.case_id == perso.case_id)
    if not meme_case:
        raise ActionImpossible("Ce monstre n'est pas sur ta case.")
    if perso.pa < PA_ATTAQUE_MONSTRE:
        raise ActionImpossible(f"Il faut {PA_ATTAQUE_MONSTRE} PA pour attaquer.")

    from equipement.services import bonus_de_combat

    equipement = bonus_de_combat(perso)
    moi, lui = _combattant_perso(perso, equipement), _combattant_monstre(msc)
    resultat = combattre(moi, lui, rng)
    perso.pa -= PA_ATTAQUE_MONSTRE
    perso.hp = moi.hp
    monstre = msc.monstre
    rapport = {"monstre": monstre.nom, "niveau": monstre.niveau, "coups": resultat.coups,
               "pv_monstre": lui.hp, "pv_monstre_max": monstre.hp, "xp": 0, "star": 0,
               "progres": [], "tue": lui.hp <= 0, "mort": moi.hp <= 0, "niveau_gagne": None}

    # Progression des compétences : une tentative par coup porté, une par coup subi (ch. 2.5).
    apprentissage = 1.1 if perso.race in ("humain", "humainnoir") else 1.0
    for competence, essais, difficulte in ((equipement["competence"], resultat.attaques[moi.nom], DIFFICULTE_ATTAQUE),
                                           ("esquive", resultat.esquives[moi.nom], DIFFICULTE_ESQUIVE),
                                           ("blocage", resultat.blocages[moi.nom], DIFFICULTE_BLOCAGE)):
        avant = getattr(perso, competence)
        valeur, haut = avant, plafond(perso, competence)
        for _ in range(essais):
            valeur = tenter_progression(valeur, haut, difficulte, apprentissage, rng)
        if valeur > avant:
            setattr(perso, competence, valeur)
            rapport["progres"].append((competence, valeur - avant))

    # Expérience (ch. 3.2) : pleine si le monstre meurt, partielle s'il est seulement blessé.
    facteur = facteur_ecart(monstre.niveau - perso.niveau)
    if lui.hp <= 0:
        xp = monstre.xp * facteur
        star = rng.randint(monstre.star // 2, monstre.star) if monstre.star else 0
        if perso.race == "nain":
            star = math.floor(star * 1.1)
        rapport["star"] = star
        perso.star += star
        msc.delete()
        if msc.lieu_id:
            from .entrainement import apres_victoire
            apres_victoire(perso, msc)
    else:
        xp = monstre.xp * 0.5 * resultat.degats_infliges[moi.nom] / monstre.hp * facteur
        msc.hp = lui.hp
        msc.save(update_fields=["hp"])
    rapport["xp"] = math.floor(xp)
    perso.xp += rapport["xp"]
    nouveau = niveau_pour_xp(perso.xp, perso.niveau)
    if nouveau > perso.niveau:
        rapport["niveau_gagne"] = nouveau
        perso.niveau = nouveau

    # Mort contre un monstre plus faible : −2 % d'honneur par niveau d'écart (ch. 3, prop. 3).
    if moi.hp <= 0 and monstre.niveau < perso.niveau:
        perso.honneur *= max(0.0, 1 - 0.02 * (perso.niveau - monstre.niveau))

    perso.save()
    return perso, rapport


@transaction.atomic
def ressusciter(personnage):
    """Retour à la capitale de sa race : 20 % des PV et PM, mal de résurrection 12 h (ch. 3.5)."""
    from comptes.models import Personnage

    perso = Personnage.objects.select_for_update().select_related("case__partie").get(pk=personnage.pk)
    if not perso.mort:
        raise ActionImpossible("Tu n'es pas mort.")
    partie = perso.case.partie
    perso.case = partie.cases.get(indice=partie.capitales[perso.race])
    perso.lieu = None  # mort au camp d'entraînement : on revient aussi à la capitale
    perso.hp = max(1, math.floor(perso.hp_max * RESURRECTION_PV))
    perso.mp = math.floor(perso.mp_max * RESURRECTION_PV)
    perso.mal_resurrection_jusqu = timezone.now() + MAL_DE_RESURRECTION
    perso.save()
    return perso
