"""Comptes, personnage unique et lutte contre le multicompte (ch. 4)."""

from django.conf import settings
from django.db import models
from django.utils import timezone

from regles.creation import CHOIX_CLASSES
from regles.races import CHOIX_RACES


class Personnage(models.Model):
    """Un compte n'a qu'un seul personnage."""

    compte = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="personnage"
    )
    nom = models.CharField(max_length=30, unique=True)
    race = models.CharField(max_length=20, choices=CHOIX_RACES)
    classe = models.CharField(max_length=30, choices=CHOIX_CLASSES)
    cree_le = models.DateTimeField(auto_now_add=True)

    vie = models.PositiveSmallIntegerField()
    force = models.PositiveSmallIntegerField()
    dexterite = models.PositiveSmallIntegerField()
    puissance = models.PositiveSmallIntegerField()
    volonte = models.PositiveSmallIntegerField()
    energie = models.PositiveSmallIntegerField()

    hp = models.PositiveIntegerField()
    hp_max = models.PositiveIntegerField()
    mp = models.PositiveIntegerField()
    mp_max = models.PositiveIntegerField()
    pa = models.PositiveSmallIntegerField()
    pa_maj = models.DateTimeField(default=timezone.now, help_text="Dernier calcul des PA")
    case = models.ForeignKey("carte.Case", null=True, blank=True, on_delete=models.SET_NULL,
                             related_name="+")

    # Progression (ch. 1.6) et ressources
    xp = models.PositiveBigIntegerField(default=0)
    niveau = models.PositiveSmallIntegerField(default=1)
    star = models.PositiveBigIntegerField(default=0)
    honneur = models.FloatField(default=0)

    # Compétences (ch. 7 et 12) : 1 à la création
    melee = models.PositiveSmallIntegerField(default=1)
    distance = models.PositiveSmallIntegerField(default=1)
    esquive = models.PositiveSmallIntegerField(default=1)
    blocage = models.PositiveSmallIntegerField(default=1)
    incantation = models.PositiveSmallIntegerField(default=1)
    survie = models.PositiveSmallIntegerField(default=1)
    dressage = models.PositiveSmallIntegerField(default=1)
    identification = models.PositiveSmallIntegerField(default=1)
    forge = models.PositiveSmallIntegerField(default=1)
    alchimie = models.PositiveSmallIntegerField(default=1)
    architecture = models.PositiveSmallIntegerField(default=1)

    # Position dans un lieu (terrain d'entraînement…). Pendant ce temps, `case` reste la
    # capitale de la race, où l'on revient en sortant.
    lieu = models.ForeignKey("carte.Lieu", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    lieu_q = models.SmallIntegerField(default=0)
    lieu_r = models.SmallIntegerField(default=0)
    tuto = models.PositiveSmallIntegerField(default=100, help_text="Étape du tutoriel (100 : terminé)")
    tuto_compteur = models.PositiveSmallIntegerField(default=0)

    mal_resurrection_jusqu = models.DateTimeField(null=True, blank=True,
                                                  help_text="Déplacements ×2 jusqu'à cette date (ch. 3.5)")

    sort_vie = models.PositiveSmallIntegerField()
    sort_mort = models.PositiveSmallIntegerField()
    sort_element = models.PositiveSmallIntegerField()
    facteur_magie = models.FloatField()

    def __str__(self):
        return self.nom

    @property
    def mort(self):
        return self.hp <= 0


class Connexion(models.Model):
    """Adresse IP et navigateur utilisés par un compte.

    Une ligne par triplet (compte, IP, navigateur), mise à jour à chaque visite.
    Les IP sont des données personnelles : elles sont effacées au bout de
    `SSO_DUREE_CONSERVATION_IP` jours (commande `purger_ip`).
    """

    compte = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="connexions"
    )
    ip = models.GenericIPAddressField()
    navigateur = models.CharField(max_length=64, help_text="Empreinte du navigateur")
    premiere = models.DateTimeField(auto_now_add=True)
    derniere = models.DateTimeField(auto_now=True)
    visites = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["compte", "ip", "navigateur"], name="connexion_unique"
            )
        ]
        indexes = [models.Index(fields=["ip"]), models.Index(fields=["navigateur"])]


class AutorisationIP(models.Model):
    """Accord des admins pour que plusieurs comptes jouent depuis la même IP."""

    ip = models.GenericIPAddressField()
    comptes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="+")
    motif = models.TextField(blank=True)
    accordee_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )
    accordee_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "autorisation d'IP partagée"
        verbose_name_plural = "autorisations d'IP partagée"

    def __str__(self):
        return f"{self.ip} ({self.comptes.count()} comptes)"


class Alerte(models.Model):
    """Signalement affiché aux admins. La sanction reste une décision humaine."""

    IP_PARTAGEE = "ip"
    NAVIGATEUR = "navigateur"
    DEMANDE = "demande"
    TYPES = [
        (IP_PARTAGEE, "Même IP sans accord"),
        (NAVIGATEUR, "Même navigateur"),
        (DEMANDE, "Demande d'accord pour une IP partagée"),
    ]

    type = models.CharField(max_length=20, choices=TYPES)
    comptes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="alertes")
    ip = models.GenericIPAddressField(null=True, blank=True)
    detail = models.TextField(blank=True)
    creee_le = models.DateTimeField(auto_now_add=True)
    traitee = models.BooleanField(default=False)

    class Meta:
        ordering = ["traitee", "-creee_le"]

    def __str__(self):
        return f"{self.get_type_display()} — {self.creee_le:%d/%m/%Y}"
