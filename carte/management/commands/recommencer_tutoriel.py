from django.core.management.base import BaseCommand

from carte.entrainement import entrer_au_camp
from comptes.models import Personnage


class Command(BaseCommand):
    help = "Renvoie des personnages au début du tutoriel, au terrain d'entraînement de leur race (pour les tests)."

    def add_arguments(self, parser):
        parser.add_argument("noms", nargs="+", help="Noms des personnages")

    def handle(self, *args, noms, **options):
        for perso in Personnage.objects.filter(nom__in=noms).select_related("case__partie"):
            entrer_au_camp(perso, perso.case.partie)
            perso.hp, perso.pa = max(perso.hp, 1), 180
            perso.save()
            self.stdout.write(f"{perso} : au {perso.lieu}, étape 1.")
