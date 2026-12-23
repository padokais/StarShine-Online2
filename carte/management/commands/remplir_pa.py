from django.core.management.base import BaseCommand
from django.utils import timezone

from comptes.models import Personnage
from regles.deplacement import PA_MAX


class Command(BaseCommand):
    help = "Remet les PA au maximum (pour les tests). Sans nom : tous les personnages."

    def add_arguments(self, parser):
        parser.add_argument("noms", nargs="*", help="Noms des personnages")

    def handle(self, *args, noms, **options):
        persos = Personnage.objects.filter(nom__in=noms) if noms else Personnage.objects.all()
        n = persos.update(pa=PA_MAX, pa_maj=timezone.now())
        self.stdout.write(f"{n} personnage(s) à {PA_MAX} PA.")
