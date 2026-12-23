from django.db import transaction

from regles.creation import STARS_DEPART, caracteristiques_de_depart

from .models import Personnage


@transaction.atomic
def creer_personnage(compte, nom, race, classe) -> Personnage:
    d = caracteristiques_de_depart(race, classe)
    perso = Personnage(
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
        star=STARS_DEPART,
    )
    from carte.models import Partie
    from carte.services import placer_a_la_capitale

    partie = Partie.en_cours()
    if partie:
        placer_a_la_capitale(perso, partie)
        if perso.case is not None:
            from carte.entrainement import entrer_au_camp

            perso.save()
            entrer_au_camp(perso, partie)  # le tutoriel commence au terrain d'entraînement
    perso.save()
    return perso
