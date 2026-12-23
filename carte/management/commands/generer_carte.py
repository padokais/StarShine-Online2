from django.core.management.base import BaseCommand

from carte.services import nouvelle_partie, placer_a_la_capitale
from comptes.models import Personnage
from regles.races import RACES


class Command(BaseCommand):
    help = "Génère une nouvelle partie : un globe, 4 races tirées au hasard, leurs capitales."

    def add_arguments(self, parser):
        parser.add_argument("--graine", type=int, help="Pour refaire exactement la même carte")
        parser.add_argument("--races", nargs="+", choices=sorted(RACES), help="Races ouvertes (sinon tirage)")
        parser.add_argument("--n", type=int, default=60, help="Finesse du globe (60 : 36 002 cases)")

    def handle(self, *args, graine, races, n, **options):
        partie = nouvelle_partie(graine, races, n)
        self.stdout.write(f"{partie} : {partie.cases.count()} cases, races {', '.join(RACES[r].nom for r in partie.races)}")
        # En développement : les personnages existants des races ouvertes vont à leur capitale.
        for perso in Personnage.objects.all():
            placer_a_la_capitale(perso, partie)
            perso.save(update_fields=["case"])
            self.stdout.write(f"  {perso} : {'à sa capitale' if perso.case else 'race non ouverte, hors carte'}")
