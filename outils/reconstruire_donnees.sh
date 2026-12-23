#!/usr/bin/env bash
# Reconstruit l'état final des données de Starshine Online (catalogues) :
#   1. charge le dump de la base du 2013-10-02 (dépôt StarshineOnline/Starshine-tools) ;
#   2. rejoue, dans l'ordre de leur ajout dans git, les mises à jour SQL postérieures
#      du dépôt StarshineOnline/Starshine-Online ;
#   3. exporte les tables de référence en JSON dans donnees/catalogue/.
#
# Usage : outils/reconstruire_donnees.sh CHEMIN_DU_DEPOT_STARSHINE_ONLINE
# Prérequis : un serveur MariaDB local (voir outils/mariadb_portable.sh), sans droits d'administrateur.
set -euo pipefail

DEPOT_ORIGINE=${1:?chemin du dépôt Starshine-Online}
RACINE=$(cd "$(dirname "$0")/.." && pwd)
OUTILS=${SSO_OUTILS:-$HOME/.local/share/sso-outils}
Q="$OUTILS/mariadb/bin/mariadb --no-defaults -S $OUTILS/mariadb.sock -uroot"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# Mises à jour postérieures au dump. update_20130304.sql est listée dans le dump comme
# appliquée, mais elle avait échoué dès sa première ligne (commentaire « --- »).
cd "$DEPOT_ORIGINE/sql"
for f in update_20130304.sql $(ls update_2013100* update_201310[1-9]* update_20131[12]* \
         update_2014* update_2015* update_2016* update_2018* update_v09_*.sql | sort -u); do
  echo "$(git log --diff-filter=A --format=%at -- "$f" | tail -1) $f"
done | sort -n | awk '{print $2}' > "$TMP/ordre.txt"

$Q -e "drop database if exists sso; create database sso character set utf8"
bzcat "$RACINE/docs/regles/donnees/starshine-2013-10-02.sql.bz2" | $Q sso
while read -r f; do
  # Certains fichiers sont en latin1 : on les convertit en UTF-8.
  # « --- » n'est pas un commentaire valide pour MySQL : on le corrige.
  encodage=$(file -b --mime-encoding "$f")
  case "$encodage" in utf-8|us-ascii) cat "$f" ;; *) iconv -f "$encodage" -t utf-8 "$f" ;; esac \
    | sed 's/^---/-- -/' > "$TMP/maj.sql"
  echo "== $f"
  $Q --force sso < "$TMP/maj.sql" 2>&1 | grep ERROR || true
done < "$TMP/ordre.txt"

python3 -I "$RACINE/outils/exporter_catalogue.py" "$OUTILS" "$RACINE"
