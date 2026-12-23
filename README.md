# StarShine-Online2

Reprise de **Starshine Online** (SSO), jeu de rôle en ligne par navigateur, gratuit et sans publicité.

L'objectif est une réécriture complète qui garde l'esprit du jeu et ses formules, en corrigeant les bugs de l'ancien code.

## État

Phase 1 : le **livre des règles** ([docs/regles/](docs/regles/)). Chaque chapitre décrit les règles de l'ancien jeu, les bugs trouvés, et les décisions prises pour la nouvelle version.

Phase 2 (en cours) : le **socle** du jeu.
- Comptes : un seul personnage par compte, suivi des IP, accord des admins pour une connexion partagée, alertes de multicompte dans l'administration.
- Création du personnage selon les règles (races, Combattant ou Magicien).
- Catalogues d'origine importés : 194 monstres, 39 classes (prérequis, plafonds, dons), 252 constructions.
- Carte : globe de 36 002 cases hexagonales (12 pentagones en mer), générée à chaque partie à partir d'une graine. 4 races tirées au hasard, capitales éloignées et équilibrées, terrain favori à proximité, routes entre capitales. Déplacement case par case, coût en PA selon le terrain, +1 PA toutes les 10 minutes.

## Données d'origine

[donnees/catalogue/](donnees/catalogue/) contient 47 tables de référence en JSON : monstres, classes, techniques, sorts, objets, armes, armures, recettes, quêtes, PNJ, rumeurs… C'est l'état final du jeu, reconstruit à partir du dump de 2013 et des mises à jour SQL de 2013 à 2018 (dépôt d'origine), rejouées dans leur ordre d'ajout. Les accents abîmés à l'origine sont réparés.

Pour reconstruire ces fichiers :

```bash
outils/mariadb_portable.sh                       # MariaDB portable, sans droits d'administrateur
outils/reconstruire_donnees.sh ../Starshine-Online
.venv/bin/python manage.py importer_catalogue
```

## Lancer le jeu sur son ordinateur

Il faut Python 3.12 ou plus récent. Aucun droit d'administrateur n'est nécessaire.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py importer_catalogue
.venv/bin/python manage.py generer_carte           # nouvelle partie (--graine N pour refaire une carte)
.venv/bin/python manage.py createsuperuser   # compte admin
.venv/bin/python manage.py runserver
```

Puis ouvrir http://127.0.0.1:8000/ (le jeu) et http://127.0.0.1:8000/admin/ (l'administration).

Tests : `.venv/bin/python manage.py test`

## Sources

- Code et données d'origine : dépôts de l'organisation [StarshineOnline](https://github.com/StarshineOnline) (licence AGPL v3).
- Le dump de la base de 2013 et les catalogues extraits sont dans [docs/regles/donnees/](docs/regles/donnees/).

## Licence

GNU Affero General Public License v3, comme le jeu d'origine (voir [LICENCE](LICENCE)).
