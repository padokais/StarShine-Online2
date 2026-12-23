from django.db import transaction

from regles.creation import caracteristiques_de_depart

from .models import Personnage


@transaction.atomic
def creer_personnage(compte, nom, race, classe) -> Personnage:
    d = caracteristiques_de_depart(race, classe)
    return Personnage.objects.create(
        compte=compte,
        nom=nom,
        race=race,
        classe=classe,
        vie=d.vie,
        force=d.force,
        dexterite=d.dexterite,
        puissance=d.puissance,
        volonte=d.volonte,
        energie=d.energie,
        hp=d.hp_max,
        hp_max=d.hp_max,
        mp=d.mp_max,
        mp_max=d.mp_max,
        pa=d.pa,
        sort_vie=d.ecoles_magie,
        sort_mort=d.ecoles_magie,
        sort_element=d.ecoles_magie,
        facteur_magie=d.facteur_magie,
    )
