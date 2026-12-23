"""Inventaire, boutiques et équipement (ch. 2.3, 6)."""

import math

from django.db import transaction

from catalogue.models import Arme, Armure
from regles.equipement import (
    ENCOMBREMENT_MAX, NIVEAU_BOUTIQUES_DEPART, PLACES_SAC, coefficient, competence_de_toucher, emplacements_arme,
)

from .models import Objet

TAUX_REVENTE = 2.5  # la boutique rachète au prix ÷ 2,5 (règle d'origine)


class EquipementImpossible(Exception):
    pass


def portes(perso):
    """Emplacement → objet porté."""
    return {o.emplacement: o for o in perso.objets.exclude(emplacement="").select_related("arme", "armure")}


def sac(perso):
    return list(perso.objets.filter(emplacement="").select_related("arme", "armure"))


def encombrement(objets):
    return sum(o.modele.encombrement for o in objets)


def en_ville(perso):
    """Les boutiques sont dans la capitale de sa race (la ville explorable viendra ensuite)."""
    return perso.lieu_id is None and perso.case is not None and perso.case.ville == perso.race


def coefficient_pour(perso, type_arme):
    return coefficient(type_arme, perso.force, perso.dexterite, perso.puissance, perso.melee,
                       perso.distance, perso.blocage, perso.incantation)


def peut_porter(perso, modele):
    """(oui ou non, raison) pour une arme ou une armure."""
    if isinstance(modele, Arme):
        c = coefficient_pour(perso, modele.type)
        if c < modele.coefficient:
            return False, f"il faut un coefficient de {modele.coefficient} (tu as {c})"
        return True, ""
    if perso.niveau < modele.niveau:
        return False, f"il faut le niveau {modele.niveau}"
    if perso.force < modele.force:
        return False, f"il faut {modele.force} en force"
    return True, ""


def catalogue_boutique(perso):
    """Ce que vendent le forgeron (armes) et l'armurerie (armures) de la capitale."""
    armes = Arme.objects.filter(niveau_boutique__lte=NIVEAU_BOUTIQUES_DEPART).order_by("type", "prix")
    armures = Armure.objects.filter(niveau_boutique__lte=NIVEAU_BOUTIQUES_DEPART).order_by("type", "prix")
    return ([(a, *peut_porter(perso, a)) for a in armes], [(a, *peut_porter(perso, a)) for a in armures])


@transaction.atomic
def acheter(personnage, genre, id_modele):
    from comptes.models import Personnage

    perso = Personnage.objects.select_for_update().select_related("case").get(pk=personnage.pk)
    if not en_ville(perso):
        raise EquipementImpossible("Les boutiques sont dans ta capitale.")
    modele_cls = {"arme": Arme, "armure": Armure}[genre]
    modele = modele_cls.objects.filter(pk=id_modele, niveau_boutique__lte=NIVEAU_BOUTIQUES_DEPART).first()
    if modele is None:
        raise EquipementImpossible("Cet objet n'est pas vendu ici.")
    if perso.star < modele.prix:
        raise EquipementImpossible(f"Il te faut {modele.prix} stars.")
    contenu = sac(perso)
    if len(contenu) >= PLACES_SAC:
        raise EquipementImpossible("Ton sac est plein.")
    if encombrement(contenu) + modele.encombrement > ENCOMBREMENT_MAX:
        raise EquipementImpossible("Ton sac est trop lourd.")
    perso.star -= modele.prix
    perso.save(update_fields=["star"])
    return Objet.objects.create(proprietaire=perso, **{genre: modele})


@transaction.atomic
def vendre(personnage, id_objet):
    from comptes.models import Personnage

    perso = Personnage.objects.select_for_update().select_related("case").get(pk=personnage.pk)
    if not en_ville(perso):
        raise EquipementImpossible("Les boutiques sont dans ta capitale.")
    objet = perso.objets.filter(pk=id_objet, emplacement="").first()
    if objet is None:
        raise EquipementImpossible("Cet objet n'est pas dans ton sac.")
    gain = math.floor(objet.modele.prix / TAUX_REVENTE)
    perso.star += gain
    perso.save(update_fields=["star"])
    objet.delete()
    return gain


@transaction.atomic
def equiper(perso, id_objet):
    objet = perso.objets.select_related("arme", "armure").filter(pk=id_objet, emplacement="").first()
    if objet is None:
        raise EquipementImpossible("Cet objet n'est pas dans ton sac.")
    ok, raison = peut_porter(perso, objet.modele)
    if not ok:
        raise EquipementImpossible(f"Tu ne peux pas porter {objet.modele.nom} : {raison}.")
    if objet.arme:
        cibles = emplacements_arme(objet.arme.mains)
    else:
        cibles = [objet.armure.type]
    deja = portes(perso)
    # Libère les emplacements visés, et l'arme à deux mains qui occupe aussi la main gauche.
    a_retirer = {deja[c].pk for c in cibles if c in deja}
    if "main_gauche" in cibles and "main_droite" in deja and deja["main_droite"].arme and deja["main_droite"].arme.deux_mains:
        a_retirer.add(deja["main_droite"].pk)
    if "main_droite" in cibles and objet.arme and objet.arme.deux_mains and "main_gauche" in deja:
        a_retirer.add(deja["main_gauche"].pk)
    if len(sac(perso)) - 1 + len(a_retirer) > PLACES_SAC:
        raise EquipementImpossible("Pas assez de place dans ton sac pour ranger ce que tu portes.")
    perso.objets.filter(pk__in=a_retirer).update(emplacement="")
    objet.emplacement = cibles[0]
    objet.save(update_fields=["emplacement"])
    from carte.entrainement import apres_equipement

    apres_equipement(perso)
    return objet


def desequiper(perso, id_objet):
    objet = perso.objets.filter(pk=id_objet).exclude(emplacement="").first()
    if objet is None:
        raise EquipementImpossible("Tu ne portes pas cet objet.")
    if len(sac(perso)) >= PLACES_SAC:
        raise EquipementImpossible("Ton sac est plein.")
    objet.emplacement = ""
    objet.save(update_fields=["emplacement"])


def bonus_de_combat(perso):
    """Ce que l'équipement apporte au combat : dégâts des armes, armure, arme principale, bouclier."""
    p = portes(perso)
    droite, gauche = p.get("main_droite"), p.get("main_gauche")
    arme = droite.arme if droite else None
    bouclier = gauche.arme if gauche and gauche.arme and gauche.arme.type == "bouclier" else None
    degats = sum(o.arme.degat for o in (droite, gauche) if o and o.arme and o.arme.type != "bouclier")
    pp = sum(o.armure.pp for o in p.values() if o.armure)
    pm = sum(o.armure.pm for o in p.values() if o.armure)
    return {
        "arme": arme, "type_arme": arme.type if arme else "", "degats": degats, "pp": pp, "pm": pm,
        "competence": competence_de_toucher(arme.type) if arme else "melee",
        "bouclier": bouclier.degat if bouclier else 0,
    }
