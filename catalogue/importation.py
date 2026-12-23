"""Import des catalogues depuis donnees/catalogue/*.json."""

import json
from pathlib import Path

from django.conf import settings
from django.db import transaction

from .models import Arme, Armure, Batiment, Classe, ClasseDon, ClassePlafond, ClasseRequis, Monstre

DOSSIER = Path(settings.BASE_DIR) / "donnees" / "catalogue"


def lire(table, dossier=None):
    return json.loads(((dossier or DOSSIER) / f"{table}.json").read_text())


def _nom_monstre(l):
    # L'Ours polaire (id 53) a un nom vide à l'origine : on le déduit de son nom interne.
    return l["nom"].strip() or l["lib"].replace("_", " ").capitalize()


def _monstre(l):
    return dict(
        lib=l["lib"], nom=_nom_monstre(l), type="bete" if l["type"] == "bête" else l["type"],
        niveau=l["level"], hp=l["hp"], pp=l["pp"], pm=l["pm"], force=l["forcex"],
        dexterite=l["dexterite"], puissance=l["puissance"], volonte=l["volonte"],
        energie=l["energie"], melee=l["melee"], esquive=l["esquive"],
        incantation=l["incantation"], blocage=l["blocage"], sort_vie=l["sort_vie"],
        sort_mort=l["sort_mort"], sort_element=l["sort_element"], arme=l["arme"] or "",
        script=l["action"] or "", xp=l["xp"], star=l["star"], butins=l["drops"] or "",
        apparition=l["spawn"], terrains=l["terrain"] or "", dressage=l["dressage"],
        description=l["description"] or "", origine=l,
    )


@transaction.atomic
def importer(dossier=None):
    bilan = {}
    for l in lire("monstre", dossier):
        Monstre.objects.update_or_create(id=l["id"], defaults=_monstre(l))
    bilan["monstres"] = Monstre.objects.count()

    for l in lire("classe", dossier):
        Classe.objects.update_or_create(
            id=l["id"], defaults=dict(nom=l["nom"], rang=l["rang"], type=l["type"], origine=l)
        )
    ClasseRequis.objects.all().delete()
    ClassePlafond.objects.all().delete()
    ClasseDon.objects.all().delete()
    for l in lire("classe_requis", dossier):
        if l["competence"] == "classe":
            Classe.objects.filter(id=l["id_classe"]).update(precedente_id=int(l["requis"]))
        else:
            ClasseRequis.objects.update_or_create(
                classe_id=l["id_classe"], competence=l["competence"],
                defaults={"valeur": float(l["requis"])},
            )
    plafonds = {}
    for l in lire("classe_permet", dossier):
        cle = (l["id_classe"], l["competence"])
        # Bug CL5 : certaines classes ont deux plafonds pour la même compétence ; on garde le plus haut.
        if cle not in plafonds or float(l["permet"]) > plafonds[cle]["valeur"]:
            plafonds[cle] = {"valeur": float(l["permet"]), "nouvelle": l["new"] == "yes"}
    ClassePlafond.objects.bulk_create(
        ClassePlafond(classe_id=c, competence=comp, **v) for (c, comp), v in plafonds.items()
    )
    ClasseDon.objects.bulk_create(
        ClasseDon(classe_id=l["id_classe"], type=l["type"], reference=int(l["competence"]))
        for l in lire("classe_comp_permet", dossier)
    )
    bilan["classes"] = Classe.objects.count()

    bonus = {}
    for l in lire("batiment_bonus", dossier):
        bonus.setdefault(l["id_batiment"], {})[l["bonus"]] = l["valeur"]
    for l in lire("batiment", dossier):
        Batiment.objects.update_or_create(
            id=l["id"],
            defaults=dict(
                nom=l["nom"], type=l["type"], hp=l["hp"], pp=l["pp"], pm=l["pm"],
                cout=l["cout"], entretien=l["entretien"],
                temps_construction=l["temps_construction"],
                point_victoire=l["point_victoire"] or 0, bonus=bonus.get(l["id"], {}), origine=l,
            ),
        )
    bilan["batiments"] = Batiment.objects.count()

    for l in lire("arme", dossier):
        Arme.objects.update_or_create(id=l["id"], defaults=dict(
            nom=l["nom"], type=l["type"], degat=l["degat"], coefficient=l["coefficient"],
            distance_tir=l["distance_tir"], mains=l["mains"], prix=l["prix"],
            niveau_boutique=l["lvl_batiment"], encombrement=l["encombrement"], origine=l))
    bilan["armes"] = Arme.objects.count()
    for l in lire("armure", dossier):
        Armure.objects.update_or_create(id=l["id"], defaults=dict(
            nom=l["nom"], type=l["type"], pp=l["PP"], pm=l["PM"], force=l["forcex"], niveau=l["niveau"],
            prix=l["prix"], niveau_boutique=l["lvl_batiment"], encombrement=l["encombrement"], origine=l))
    bilan["armures"] = Armure.objects.count()
    return bilan
