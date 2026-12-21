#!/usr/bin/env bash
# Arrête Keycloak (données conservées). Ne touche à aucun service partagé géré ailleurs.
set -euo pipefail
cd "$(dirname "$0")/.."
service/compose.sh stop
echo "Keycloak arrêté."
