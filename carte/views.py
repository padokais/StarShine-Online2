from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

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
    return render(request, "carte/jeu.html", {"perso": perso, **vue_locale(perso)})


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
    return render(request, gabarit, {"perso": perso, "erreur": erreur, **vue_locale(perso)})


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
    return render(request, gabarit, {"perso": perso, **contexte, **vue_locale(perso)})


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
