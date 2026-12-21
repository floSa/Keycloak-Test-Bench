#!/usr/bin/env bash
# Démarre Keycloak (données conservées) et attend qu'il réponde.
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; . banc-essai/communs/banc.env; set +a
service/compose.sh up -d --quiet-pull
for _ in $(seq 120); do
  curl -s -m 5 -o /dev/null -w '%{http_code}' "$URL_UI/realms/master" | grep -q '^200$' && { echo "Keycloak répond : $URL_UI"; exit 0; }
  sleep 1
done
echo "pas de réponse sur $URL_UI après 2 minutes : voir service/compose.sh logs --tail 50" >&2
exit 1
