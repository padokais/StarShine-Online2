from django.shortcuts import redirect
from django.urls import reverse

from .multicompte import adresse_ip, empreinte_navigateur, enregistrer_visite

# Pages accessibles même quand l'IP est bloquée.
PAGES_LIBRES = ("ip_partagee", "deconnexion")


class MulticompteMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        utilisateur = request.user
        if utilisateur.is_authenticated and not utilisateur.is_staff:
            ip = adresse_ip(request)
            autorise = enregistrer_visite(utilisateur, ip, empreinte_navigateur(request))
            libres = [reverse(f"comptes:{nom}") for nom in PAGES_LIBRES]
            if not autorise and request.path not in libres:
                return redirect("comptes:ip_partagee")
        return self.get_response(request)
