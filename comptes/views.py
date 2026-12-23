from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render

from .forms import DemandeAccordForm, InscriptionForm
from .models import Alerte
from .multicompte import adresse_ip
from .services import creer_personnage


def accueil(request):
    personnage = getattr(request.user, "personnage", None) if request.user.is_authenticated else None
    return render(request, "comptes/accueil.html", {"personnage": personnage})


def inscription(request):
    if request.user.is_authenticated:
        return redirect("comptes:accueil")
    form = InscriptionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            compte = form.save()
            creer_personnage(compte, **{k: form.cleaned_data[k] for k in ("nom", "race", "classe")})
        login(request, compte)
        return redirect("comptes:accueil")
    return render(request, "comptes/inscription.html", {"form": form})


@login_required
def ip_partagee(request):
    form = DemandeAccordForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        ip = adresse_ip(request)
        alerte = Alerte.objects.create(
            type=Alerte.DEMANDE, ip=ip, detail=form.cleaned_data["motif"]
        )
        alerte.comptes.add(request.user)
        messages.success(request, "Ta demande est envoyée aux admins.")
        return redirect("comptes:ip_partagee")
    return render(request, "comptes/ip_partagee.html", {"form": form})
