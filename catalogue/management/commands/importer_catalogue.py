from django.core.management.base import BaseCommand

from catalogue.importation import importer


class Command(BaseCommand):
    help = "Importe les catalogues d'origine (donnees/catalogue/*.json). Peut être relancée sans risque."

    def handle(self, *args, **options):
        for nom, nombre in importer().items():
            self.stdout.write(f"{nom} : {nombre}")
