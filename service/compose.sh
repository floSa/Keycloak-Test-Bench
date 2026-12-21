#!/usr/bin/env bash
# docker compose pour Keycloak. Variables : banc.env (publiques) et donnees/keycloak/.env (secrets).
# Usage : service/compose.sh up -d | stop | ps | logs … | down -v
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; . banc-essai/communs/banc.env; set +a
exec docker compose --progress quiet --env-file "donnees/${SOLUTION}/.env" -f service/compose.yml "$@"
