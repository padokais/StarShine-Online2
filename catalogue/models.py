"""Catalogues repris de Starshine Online (état final reconstruit, voir outils/).

Chaque modèle garde l'identifiant d'origine comme clé primaire, des champs typés
pour ce que les règles utilisent, et la ligne d'origine complète dans `origine`.
"""

from django.db import models


class Origine(models.Model):
    origine = models.JSONField(default=dict, help_text="Ligne d'origine complète")

    class Meta:
        abstract = True


class Monstre(Origine):
    BETE, HUMANOIDE, MAGIQUE, PNJ = "bete", "humanoide", "magique", "npc"
    TYPES = [(BETE, "Bête"), (HUMANOIDE, "Humanoïde"), (MAGIQUE, "Magique"), (PNJ, "PNJ")]

    id = models.PositiveIntegerField(primary_key=True)
    lib = models.CharField(max_length=60)
    nom = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=TYPES)
    niveau = models.IntegerField()
    hp = models.PositiveIntegerField()
    pp = models.IntegerField()
    pm = models.IntegerField()
    force = models.IntegerField()
    dexterite = models.IntegerField()
    puissance = models.IntegerField()
    volonte = models.IntegerField()
    energie = models.IntegerField()
    melee = models.IntegerField()
    esquive = models.IntegerField()
    incantation = models.IntegerField()
    blocage = models.IntegerField()
    sort_vie = models.IntegerField()
    sort_mort = models.IntegerField()
    sort_element = models.IntegerField()
    arme = models.CharField(max_length=20, blank=True)
    script = models.TextField(blank=True, help_text="Script de combat (ch. 2)")
    xp = models.PositiveIntegerField()
    star = models.PositiveIntegerField()
    butins = models.TextField(blank=True)
    apparition = models.IntegerField(help_text="0 = monstre unique")
    terrains = models.CharField(max_length=200, blank=True)
    dressage = models.PositiveIntegerField(help_text="Difficulté ; 999999 = indressable")
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["niveau", "nom"]

    def __str__(self):
        return f"{self.nom} (niv. {self.niveau})"

    @property
    def dressable(self):
        return self.dressage != 999999


class Classe(Origine):
    id = models.PositiveIntegerField(primary_key=True)
    nom = models.CharField(max_length=50)
    rang = models.PositiveSmallIntegerField()
    type = models.CharField(max_length=20)
    precedente = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name="suivantes")

    class Meta:
        ordering = ["rang", "id"]

    def __str__(self):
        return self.nom


class ClasseRequis(models.Model):
    """Minimum exigé pour entrer dans la classe (réputation, compétences)."""

    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name="requis")
    competence = models.CharField(max_length=40)
    valeur = models.FloatField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["classe", "competence"], name="requis_unique")]


class ClassePlafond(models.Model):
    """Plafond d'une compétence pour la classe ; `nouvelle` : compétence apprise en entrant."""

    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name="plafonds")
    competence = models.CharField(max_length=40)
    valeur = models.FloatField()
    nouvelle = models.BooleanField(default=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["classe", "competence"], name="plafond_unique")]


class ClasseDon(models.Model):
    """Technique ou sort offert en entrant dans la classe."""

    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name="dons")
    type = models.CharField(max_length=20)
    reference = models.PositiveIntegerField()


class Batiment(Origine):
    id = models.PositiveIntegerField(primary_key=True)
    nom = models.CharField(max_length=60)
    type = models.CharField(max_length=20)
    hp = models.PositiveIntegerField()
    pp = models.IntegerField()
    pm = models.IntegerField()
    cout = models.PositiveBigIntegerField()
    entretien = models.IntegerField()
    temps_construction = models.PositiveIntegerField(help_text="En secondes")
    point_victoire = models.PositiveIntegerField()
    bonus = models.JSONField(default=dict, help_text="Bonus (portée, dégâts, rechargement…)")

    class Meta:
        ordering = ["type", "id"]

    def __str__(self):
        return self.nom


class Arme(Origine):
    """Arme (ch. 2.3). Pour la porter : coefficient du personnage ≥ `coefficient`
    (mêlée : force × mêlée ; tir : (force + dextérité) / 2 × distance ;
    bouclier : (force + dextérité) / 2 × blocage ; bâton : puissance × incantation)."""

    id = models.PositiveIntegerField(primary_key=True)
    nom = models.CharField(max_length=100)
    type = models.CharField(max_length=20)
    degat = models.IntegerField()
    coefficient = models.PositiveIntegerField()
    distance_tir = models.PositiveSmallIntegerField()
    mains = models.CharField(max_length=40, help_text="main_droite, main_gauche ou les deux")
    prix = models.PositiveIntegerField()
    niveau_boutique = models.PositiveSmallIntegerField(help_text="Niveau du forgeron qui la vend (9 et plus : pas en boutique)")
    encombrement = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["type", "prix"]

    def __str__(self):
        return self.nom

    @property
    def deux_mains(self):
        return self.mains == "main_droite;main_gauche"


class Armure(Origine):
    """Pièce d'armure (ch. 2.3). Pour la porter : niveau ≥ `niveau` et force ≥ `force`."""

    id = models.PositiveIntegerField(primary_key=True)
    nom = models.CharField(max_length=100)
    type = models.CharField(max_length=20, help_text="Emplacement : torse, tete, jambe, main, chaussure, ceinture, cou, dos, doigt")
    pp = models.IntegerField()
    pm = models.IntegerField()
    force = models.PositiveSmallIntegerField()
    niveau = models.PositiveSmallIntegerField()
    prix = models.PositiveIntegerField()
    niveau_boutique = models.PositiveSmallIntegerField()
    encombrement = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["type", "prix"]

    def __str__(self):
        return self.nom
