#!/usr/bin/env bash
# Installe et démarre un MariaDB portable dans ~/.local/share/sso-outils (sans droits d'administrateur).
# Il ne sert qu'à reconstruire les données d'origine ; le jeu utilise SQLite ou PostgreSQL.
set -euo pipefail
VERSION=10.11.10
OUTILS=${SSO_OUTILS:-$HOME/.local/share/sso-outils}
URL=https://archive.mariadb.org/mariadb-$VERSION/bintar-linux-systemd-x86_64
ARCHIVE=mariadb-$VERSION-linux-systemd-x86_64.tar.gz
mkdir -p "$OUTILS" && cd "$OUTILS"
if [ ! -x mariadb/bin/mariadbd ]; then
  curl -sSfL -o "$ARCHIVE" "$URL/$ARCHIVE"
  curl -sSfL "$URL/sha256sums.txt" | grep " ./$ARCHIVE\$" | sed "s# ./# #" | sha256sum -c -
  tar xzf "$ARCHIVE" && rm "$ARCHIVE"
  ln -sfn "mariadb-$VERSION-linux-systemd-x86_64" mariadb
  mariadb/scripts/mariadb-install-db --basedir="$OUTILS/mariadb" --datadir="$OUTILS/donnees-mariadb" \
    --auth-root-authentication-method=normal > install.log
fi
repond() { mariadb/bin/mariadb-admin --no-defaults -S "$OUTILS/mariadb.sock" -uroot ping >/dev/null 2>&1; }
if ! repond; then
  rm -f mariadb.sock
  mariadb/bin/mariadbd --no-defaults --basedir="$OUTILS/mariadb" --datadir="$OUTILS/donnees-mariadb" \
    --socket="$OUTILS/mariadb.sock" --skip-networking --sql-mode="" > serveur.log 2>&1 &
  for _ in $(seq 30); do repond && break; sleep 1; done
  repond || { echo "MariaDB ne démarre pas, voir $OUTILS/serveur.log" >&2; exit 1; }
fi
echo "MariaDB prêt : $OUTILS/mariadb.sock (arrêt : mariadb/bin/mariadb-admin --no-defaults -S mariadb.sock -uroot shutdown)"
