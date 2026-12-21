#!/usr/bin/env bash
# Sauvegarde Keycloak sans l'arrêter : une copie cohérente de la base (pg_dump) et le fichier des secrets.
# Usage : service/sauvegarder.sh   → donnees/sauvegardes/keycloak-<date>.tar.gz (contient des secrets : à garder à l'abri)
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; . banc-essai/communs/banc.env; set +a
umask 077
mkdir -p donnees/sauvegardes
A="donnees/sauvegardes/${SOLUTION}-$(date +%Y%m%d-%H%M%S).tar.gz"
T=$(mktemp -d donnees/sauvegardes/.en-cours-XXXX); trap 'rm -rf "$T"' EXIT
service/compose.sh exec -T postgres pg_dump -U keycloak -Fc keycloak > "$T/base.dump"
service/compose.sh exec -T postgres pg_restore -l < "$T/base.dump" | grep 'TABLE DATA public user_entity' >/dev/null \
  || { echo "ÉCHEC : la copie de la base est illisible ou vide" >&2; exit 1; }
cp donnees/$SOLUTION/.env "$T/env"
echo "$VERSION" > "$T/version"
tar -czf "$A" -C "$T" base.dump env version
echo "$A ($(du -h "$A" | cut -f1))"
