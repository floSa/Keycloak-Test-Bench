#!/usr/bin/env bash
# Remplace la base actuelle par celle d'une sauvegarde faite par sauvegarder.sh.
# L'archive est contrôlée d'abord ; la base actuelle est sauvegardée avant d'être remplacée.
# Usage : service/restaurer.sh donnees/sauvegardes/keycloak-….tar.gz
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; . banc-essai/communs/banc.env; set +a
A="${1:?usage : service/restaurer.sh donnees/sauvegardes/keycloak-….tar.gz}"
umask 077
mkdir -p donnees/sauvegardes "donnees/$SOLUTION"
T=$(mktemp -d donnees/sauvegardes/.en-cours-XXXX); trap 'rm -rf "$T"' EXIT
tar -xzf "$A" -C "$T" base.dump env version || { echo "archive illisible ou incomplète : rien n'a été modifié" >&2; exit 1; }
archive=$(cat "$T/version")
cible=$(docker compose --env-file "$T/env" -f service/compose.yml config --images | sed -n 's/.*keycloak:\([0-9.]*\).*/\1/p')
if [ "$archive" != "$cible" ]; then
  # une base plus récente que Keycloak : l'ancienne version démarrerait sans rien dire
  [ "$(printf '%s\n' "$archive" "$cible" | sort -V | tail -1)" = "$cible" ] \
    || { echo "archive de la version $archive, plus récente que Keycloak $cible : rien n'a été modifié" >&2; exit 1; }
  echo "archive de la version $archive : Keycloak $cible mettra la base à niveau"
fi
if docker volume inspect "${PREFIXE}-postgres-donnees" >/dev/null 2>&1; then
  # le mot de passe de la base est fixé à la création du volume : garder le fichier .env actuel
  [ -f "donnees/$SOLUTION/.env" ] || { echo "la base existe mais donnees/$SOLUTION/.env manque : l'extraire de l'archive, ou supprimer avec nettoyer.sh" >&2; exit 1; }
  service/compose.sh up -d --wait postgres >/dev/null 2>&1
  cote=$(service/sauvegarder.sh)   # seul sur sa ligne : un échec arrête le script avant tout effacement
  echo "base actuelle mise de côté : $cote"
else
  cp "$T/env" "donnees/$SOLUTION/.env"
  service/compose.sh up -d --wait postgres >/dev/null 2>&1
fi
service/compose.sh exec -T postgres pg_restore -l < "$T/base.dump" | grep 'TABLE DATA public user_entity' >/dev/null \
  || { echo "la copie de la base est illisible : rien n'a été modifié" >&2; exit 1; }
service/compose.sh stop keycloak >/dev/null 2>&1
service/compose.sh exec -T postgres psql -q -U keycloak -d postgres -c 'DROP DATABASE keycloak WITH (FORCE)' -c 'CREATE DATABASE keycloak'
service/compose.sh exec -T postgres pg_restore -U keycloak -d keycloak --exit-on-error < "$T/base.dump"
service/demarrer.sh
echo "restauré depuis $A"
