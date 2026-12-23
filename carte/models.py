from django.db import models

from regles.deplacement import CHOIX_TERRAINS


class Partie(models.Model):
    """Une partie : une carte générée et un tirage de races (ch. 4 et 10)."""

    graine = models.BigIntegerField()
    n = models.PositiveSmallIntegerField(help_text="Finesse du globe : 10 n² + 2 cases")
    races = models.JSONField(help_text="Races ouvertes")
    capitales = models.JSONField(help_text="Case de la capitale de chaque race")
    active = models.BooleanField(default=True)
    image_monde = models.BinaryField(null=True, blank=True, help_text="Planisphère du globe (PNG)")
    creee_le = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Partie {self.pk} (graine {self.graine})"

    @classmethod
    def en_cours(cls):
        return cls.objects.filter(active=True).order_by("-creee_le").first()


class Case(models.Model):
    partie = models.ForeignKey(Partie, on_delete=models.CASCADE, related_name="cases")
    indice = models.PositiveIntegerField()
    terrain = models.CharField(max_length=20, choices=CHOIX_TERRAINS)
    sous_terrain = models.CharField(max_length=20, blank=True, help_text="Terrain sous une route ou une ville")
    routes = models.JSONField(default=list, blank=True, help_text="Cases voisines reliées par la route")
    ville = models.CharField(max_length=20, blank=True, help_text="Race de la capitale qui occupe la case")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["partie", "indice"], name="case_unique")]

    def __str__(self):
        return f"{self.get_terrain_display()} ({self.indice})"


class Lieu(models.Model):
    """Une petite carte à part : terrain d'entraînement (et plus tard villes, donjons)."""

    ENTRAINEMENT = "entrainement"
    TYPES = [(ENTRAINEMENT, "Terrain d'entraînement")]

    partie = models.ForeignKey(Partie, on_delete=models.CASCADE, related_name="lieux")
    type = models.CharField(max_length=20, choices=TYPES)
    race = models.CharField(max_length=20, blank=True)
    nom = models.CharField(max_length=100)
    rayon = models.PositiveSmallIntegerField()
    terrains = models.JSONField(help_text="« q,r » → terrain")
    points = models.JSONField(help_text="Points remarquables : nom → [q, r]")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["partie", "type", "race"], name="lieu_unique")]

    def __str__(self):
        return self.nom


class MonstreSurCarte(models.Model):
    """Un monstre vivant sur une case du globe (ch. 11.2) ou d'un lieu."""

    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name="monstres", null=True, blank=True)
    lieu = models.ForeignKey(Lieu, on_delete=models.CASCADE, related_name="monstres", null=True, blank=True)
    lieu_q = models.SmallIntegerField(null=True, blank=True)
    lieu_r = models.SmallIntegerField(null=True, blank=True)
    monstre = models.ForeignKey("catalogue.Monstre", on_delete=models.CASCADE, related_name="+")
    hp = models.PositiveIntegerField()
    mort_naturelle = models.DateTimeField(help_text="Le monstre disparaît à cette date")

    class Meta:
        verbose_name = "monstre sur la carte"
        verbose_name_plural = "monstres sur la carte"
        indexes = [models.Index(fields=["case"])]

    def __str__(self):
        return f"{self.monstre.nom} ({self.hp}/{self.monstre.hp} PV)"
