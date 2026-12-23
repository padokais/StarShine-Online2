from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .services import DeplacementImpossible, deplacer, mettre_a_jour_pa, minicarte_png, vue_locale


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
def minicarte(request):
    perso = _personnage(request)
    if perso is None or perso.case is None:
        raise Http404
    if request.GET.get("monde"):
        image = minicarte_png(perso, rayon=90, taille=600)  # tout l'hémisphère visible
    else:
        image = minicarte_png(perso)
    reponse = HttpResponse(image, content_type="image/png")
    # Le paramètre ?c= change à chaque déplacement : l'image peut rester en cache.
    reponse["Cache-Control"] = "private, max-age=3600"
    return reponse


@login_required
def planisphere(request):
    perso = _personnage(request)
    if perso is None or perso.case is None or not perso.case.partie.image_monde:
        raise Http404
    reponse = HttpResponse(bytes(perso.case.partie.image_monde), content_type="image/png")
    reponse["Cache-Control"] = "private, max-age=86400"
    return reponse
