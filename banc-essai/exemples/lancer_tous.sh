#!/usr/bin/env bash
# Rejoue les exemples sans navigateur et garde leurs sorties dans sorties_verifiees.txt.
# Les exemples 01, 02, 05 et 09 (navigateur) sont rejoués par banc-essai/keycloak/captures/manuel.py et essai_protection.py.
# Usage : banc-essai/exemples/lancer_tous.sh
set -euo pipefail
cd "$(dirname "$0")"
exec > >(tee sorties_verifiees.txt) 2>&1
servir() { uv run -q uvicorn "$1:app" --port 18502 --log-level error & P=$!; for _ in $(seq 50); do curl -s -o /dev/null http://127.0.0.1:18502/docs && return; sleep 0.2; done; }
arreter() { kill "$P"; wait "$P" 2>/dev/null || true; }
demander() { curl -s -w '  (HTTP %{http_code})\n' http://127.0.0.1:18502/question -H 'Content-Type: application/json' "$@" -d '{"question": "Combien de pneus ?"}'; }
trap 'kill "$P" 2>/dev/null || true' EXIT
echo "# 03_api_ouverte.py, sans jeton"; servir 03_api_ouverte; demander; arreter
echo "# 04_api_protegee.py, sans jeton"; servir 04_api_protegee; demander
echo "# 04_api_protegee.py, jeton inventé"; demander -H 'Authorization: Bearer faux'
echo "# 06_programme.py"; uv run -q --env-file .env python 06_programme.py
arreter
for f in 07_outils_ouverts 08_outils_proteges; do
  echo "# $f.py, liste des outils sans jeton"
  uv run -q python $f.py >/dev/null 2>&1 & P=$!
  for _ in $(seq 50); do curl -s -o /dev/null http://127.0.0.1:18503/ && break; sleep 0.2; done
  ./10_demander_outils.sh | tr -d '\r' | grep -v '^date:' | cut -c1-400; echo
  arreter
done
