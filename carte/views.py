from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from . import entrainement
from .combat import ActionImpossible, attaquer_monstre, ressusciter
from .services import DeplacementImpossible, deplacer, mettre_a_jour_pa, vue_locale


def _personnage(request):
    return getattr(request.user, "personnage", None)


@login_required
def jeu(request):
    perso = _personnage(request)
    if perso is None or perso.case is None:
        messages.info(request, "Ton personnage n'est pas encore sur la carte.")
        return redirect("comptes:accueil")
    mettre_a_jour_pa(perso)
    perso.save(update_fields=["pa", "pa_maj"])
    return render(request, "carte/jeu.html", {"perso": perso, **_vue(perso)})


def _vue(perso):
    return entrainement.vue_lieu(perso) if perso.lieu_id else vue_locale(perso)


@login_required
@require_POST
def aller(request, indice):
    perso = _personnage(request)
    erreur = None
    try:
        perso = deplacer(perso, indice)
    except DeplacementImpossible as e:
        erreur = str(e)
        mettre_a_jour_pa(perso)
    gabarit = "carte/_carte.html" if request.headers.get("HX-Request") else "carte/jeu.html"
    if erreur and not request.headers.get("HX-Request"):
        messages.error(request, erreur)
    return render(request, gabarit, {"perso": perso, "erreur": erreur, **_vue(perso)})


@login_required
def planisphere(request):
    perso = _personnage(request)
    if perso is None or perso.case is None or not perso.case.partie.image_monde:
        raise Http404
    reponse = HttpResponse(bytes(perso.case.partie.image_monde), content_type="image/png")
    # L'adresse contient le numéro de la partie (?p=) : une nouvelle partie change l'adresse,
    # donc le navigateur ne peut pas réafficher le monde de la partie précédente.
    reponse["Cache-Control"] = "private, max-age=86400"
    return reponse


def _repondre(request, perso, **contexte):
    gabarit = "carte/_carte.html" if request.headers.get("HX-Request") else "carte/jeu.html"
    if contexte.get("erreur") and not request.headers.get("HX-Request"):
        messages.error(request, contexte["erreur"])
    return render(request, gabarit, {"perso": perso, **contexte, **_vue(perso)})


@login_required
@require_POST
def attaquer(request, id_monstre):
    perso = _personnage(request)
    try:
        perso, rapport = attaquer_monstre(perso, id_monstre)
    except ActionImpossible as e:
        mettre_a_jour_pa(perso)
        return _repondre(request, perso, erreur=str(e))
    return _repondre(request, perso, rapport=rapport)


@login_required
@require_POST
def revenir(request):
    perso = _personnage(request)
    try:
        perso = ressusciter(perso)
    except ActionImpossible as e:
        return _repondre(request, perso, erreur=str(e))
    return _repondre(request, perso)


def _action_lieu(request, fonction, *args):
    perso = _personnage(request)
    try:
        perso = fonction(perso, *args)
    except (DeplacementImpossible, ActionImpossible) as e:
        mettre_a_jour_pa(perso)
        return _repondre(request, perso, erreur=str(e))
    return _repondre(request, perso)


@login_required
@require_POST
def pas(request, direction):
    return _action_lieu(request, entrainement.faire_un_pas, direction)


@login_required
@require_POST
def parler(request, pnj):
    return _action_lieu(request, entrainement.parler, pnj)


@login_required
@require_POST
def sortir(request):
    return _action_lieu(request, entrainement.sortir, request.POST.get("passer") == "1")
