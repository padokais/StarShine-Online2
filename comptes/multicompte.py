"""Détection du multicompte (ch. 4, « Un seul personnage par compte »).

Règles :
- chaque visite d'un compte connecté enregistre son IP et l'empreinte de son
  navigateur ;
- si un autre compte a joué depuis la même IP sans accord des admins, une
  alerte est créée, et le compte arrivé le plus tard sur cette IP est bloqué
  jusqu'à l'accord ;
- un navigateur identique entre deux comptes crée seulement une alerte (indice
  plus faible : deux navigateurs du même modèle se ressemblent).

Les autres indices du ch. 4 (connexions alternées, échanges entre comptes qui
ne se croisent jamais) viendront avec les actions de jeu correspondantes.
"""

import hashlib
from datetime import timedelta

from django.conf import settings
from django.db.models import F
from django.utils import timezone

from .models import Alerte, AutorisationIP, Connexion


def empreinte_navigateur(request) -> str:
    texte = "|".join(
        request.META.get(cle, "")
        for cle in ("HTTP_USER_AGENT", "HTTP_ACCEPT_LANGUAGE")
    )
    return hashlib.sha256(texte.encode()).hexdigest()


def adresse_ip(request) -> str:
    # Derrière un proxy de confiance, l'IP réelle est dans X-Forwarded-For.
    if getattr(settings, "SSO_DERRIERE_PROXY", False):
        transmise = request.META.get("HTTP_X_FORWARDED_FOR", "")
        if transmise:
            return transmise.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")


def fenetre():
    return timezone.now() - timedelta(days=settings.SSO_FENETRE_MULTICOMPTE)


def _autorises(ip, compte_a, compte_b) -> bool:
    return (
        AutorisationIP.objects.filter(ip=ip, comptes=compte_a)
        .filter(comptes=compte_b)
        .exists()
    )


def _signaler(type_alerte, ip, comptes, detail):
    ids = sorted(c.pk for c in comptes)
    existantes = Alerte.objects.filter(type=type_alerte, traitee=False, ip=ip)
    for alerte in existantes:
        if sorted(alerte.comptes.values_list("pk", flat=True)) == ids:
            return alerte
    alerte = Alerte.objects.create(type=type_alerte, ip=ip, detail=detail)
    alerte.comptes.set(comptes)
    return alerte


def enregistrer_visite(compte, ip, navigateur) -> bool:
    """Enregistre la visite et renvoie False si le compte doit être bloqué."""
    connexion, creee = Connexion.objects.get_or_create(
        compte=compte, ip=ip, navigateur=navigateur
    )
    if not creee:
        Connexion.objects.filter(pk=connexion.pk).update(
            visites=F("visites") + 1, derniere=timezone.now()
        )

    recentes = Connexion.objects.filter(derniere__gte=fenetre()).exclude(compte=compte)
    premiere_ici = (
        Connexion.objects.filter(compte=compte, ip=ip).order_by("premiere").first()
    )

    autorise = True
    for autre in recentes.filter(ip=ip).select_related("compte"):
        if _autorises(ip, compte, autre.compte):
            continue
        _signaler(
            Alerte.IP_PARTAGEE,
            ip,
            [compte, autre.compte],
            f"{compte} et {autre.compte} jouent depuis {ip} sans accord.",
        )
        if autre.premiere <= premiere_ici.premiere:
            autorise = False

    for autre in recentes.filter(navigateur=navigateur).exclude(ip=ip).select_related("compte"):
        _signaler(
            Alerte.NAVIGATEUR,
            None,
            [compte, autre.compte],
            f"{compte} et {autre.compte} utilisent le même navigateur.",
        )
    return autorise


def purger_ip(maintenant=None) -> int:
    maintenant = maintenant or timezone.now()
    limite = maintenant - timedelta(days=settings.SSO_DUREE_CONSERVATION_IP)
    supprimees, _ = Connexion.objects.filter(derniere__lt=limite).delete()
    return supprimees
