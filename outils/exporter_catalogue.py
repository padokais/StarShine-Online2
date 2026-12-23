"""Exporte les tables de référence de la base reconstruite en JSON (une table par fichier).

Usage : python3 outils/exporter_catalogue.py DOSSIER_OUTILS RACINE_DU_PROJET
"""

import json
import subprocess
import sys
from pathlib import Path

outils, racine = Path(sys.argv[1]), Path(sys.argv[2])
client = [str(outils / "mariadb/bin/mariadb"), "--no-defaults", "-S", str(outils / "mariadb.sock"),
          "-uroot", "--default-character-set=utf8mb4", "sso", "--batch", "--raw", "-N", "-e"]


def reparer(valeur):
    """Répare un texte encodé deux fois en UTF-8 (« dÃ©gÃ¢ts » → « dégâts »), déjà présent à l'origine."""
    if isinstance(valeur, str) and "Ã" in valeur:
        try:
            return valeur.encode("cp1252").decode("utf-8")
        except UnicodeError:
            return valeur
    return valeur


def sql(requete):
    return subprocess.run(client + [requete], capture_output=True, check=True).stdout.decode("utf-8")


tables = [ligne.strip() for ligne in (racine / "outils/tables_catalogue.txt").read_text().splitlines()
          if ligne.strip() and not ligne.startswith("#")]
sortie = racine / "donnees/catalogue"
sortie.mkdir(parents=True, exist_ok=True)

for table in tables:
    colonnes = [ligne.split("\t") for ligne in sql(
        "select column_name, ifnull(character_set_name, '') from information_schema.columns "
        f"where table_schema = 'sso' and table_name = '{table}' order by ordinal_position"
    ).splitlines()]
    # Certaines tables sont en latin1 : les colonnes texte sont converties en UTF-8.
    paires = ", ".join(
        f"'{nom}', " + (f"convert(`{nom}` using utf8mb4)" if jeu else f"`{nom}`")
        for nom, jeu in colonnes
    )
    brut = sql("set session group_concat_max_len = 1000000000; "
               f"select json_arrayagg(json_object({paires})) from `{table}`").strip()
    lignes = json.loads(brut) if brut and brut != "NULL" else []
    lignes = [{cle: reparer(valeur) for cle, valeur in ligne.items()} for ligne in lignes]
    if lignes and "id" in lignes[0]:
        lignes.sort(key=lambda ligne: ligne["id"])
    (sortie / f"{table}.json").write_text(json.dumps(lignes, ensure_ascii=False, indent=1) + "\n")
    print(f"{table}: {len(lignes)}")
