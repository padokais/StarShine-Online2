from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from regles.equipement import EMPLACEMENTS, ENCOMBREMENT_MAX, PLACES_SAC

from . import services


def _contexte(perso, **extra):
    portes = services.portes(perso)
    contenu = services.sac(perso)
    armes, armures = services.catalogue_boutique(perso) if services.en_ville(perso) else ([], [])
    deux_mains = portes.get("main_droite") and portes["main_droite"].arme and portes["main_droite"].arme.deux_mains
    return {
        "perso": perso,
        "emplacements": [(code, nom, portes.get(code), code == "main_gauche" and deux_mains) for code, nom in EMPLACEMENTS],
        "sac": [(o, *services.peut_porter(perso, o.modele)) for o in contenu],
        "places": (len(contenu), PLACES_SAC), "poids": (services.encombrement(contenu), ENCOMBREMENT_MAX),
        "en_ville": services.en_ville(perso), "armes": armes, "armures": armures,
        "bonus": services.bonus_de_combat(perso), "taux_revente": services.TAUX_REVENTE, **extra,
    }


def _reponse(request, perso, **extra):
    gabarit = "equipement/_equipement.html" if request.headers.get("HX-Request") else "equipement/page.html"
    return render(request, gabarit, _contexte(perso, **extra))


def _perso(request):
    return getattr(request.user, "personnage", None)


@login_required
def page(request):
    perso = _perso(request)
    if perso is None:
        return redirect("comptes:accueil")
    return _reponse(request, perso)


def _action(request, fonction, *args, succes=None):
    perso = _perso(request)
    try:
        resultat = fonction(perso, *args)
        message = succes(resultat) if succes else None
        perso.refresh_from_db()
        return _reponse(request, perso, message=message)
    except services.EquipementImpossible as e:
        return _reponse(request, perso, erreur=str(e))


@login_required
@require_POST
def acheter(request, genre, id_modele):
    return _action(request, services.acheter, genre, id_modele, succes=lambda o: f"Tu achètes {o.modele.nom}.")


@login_required
@require_POST
def vendre(request, id_objet):
    return _action(request, services.vendre, id_objet, succes=lambda g: f"Vendu pour {g} stars.")


@login_required
@require_POST
def equiper(request, id_objet):
    return _action(request, services.equiper, id_objet, succes=lambda o: f"Tu t'équipes : {o.modele.nom}.")


@login_required
@require_POST
def desequiper(request, id_objet):
    return _action(request, services.desequiper, id_objet)
