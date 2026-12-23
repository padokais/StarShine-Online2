from django.core.management.base import BaseCommand

from comptes.multicompte import purger_ip


class Command(BaseCommand):
    help = "Efface les IP plus anciennes que la durée de conservation (à lancer chaque nuit)."

    def handle(self, *args, **options):
        n = purger_ip()
        self.stdout.write(f"{n} connexions effacées.")
