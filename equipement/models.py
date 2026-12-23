from django.db import models

from regles.equipement import EMPLACEMENTS


class Objet(models.Model):
    """Un objet possédé : dans le sac (emplacement vide) ou porté."""

    proprietaire = models.ForeignKey("comptes.Personnage", on_delete=models.CASCADE, related_name="objets")
    arme = models.ForeignKey("catalogue.Arme", null=True, blank=True, on_delete=models.CASCADE, related_name="+")
    armure = models.ForeignKey("catalogue.Armure", null=True, blank=True, on_delete=models.CASCADE, related_name="+")
    emplacement = models.CharField(max_length=20, blank=True, choices=EMPLACEMENTS,
                                   help_text="Vide : dans le sac. Une arme à deux mains est portée en main droite.")

    class Meta:
        constraints = [models.CheckConstraint(
            condition=models.Q(arme__isnull=False) ^ models.Q(armure__isnull=False), name="arme_ou_armure")]

    @property
    def modele(self):
        return self.arme or self.armure

    def __str__(self):
        return str(self.modele)
