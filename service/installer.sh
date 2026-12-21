#!/usr/bin/env bash
# Installe Keycloak 26.8.4 : secrets, démarrage, attente. Peut être relancé sans risque.
# Journal : banc-essai/resultats/keycloak/installation-<date>.log
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; . banc-essai/communs/banc.env; set +a
D="$PWD/donnees/$SOLUTION"
LOG="banc-essai/resultats/$SOLUTION/installation-$(date +%F).log"
mkdir -p "$D" "$(dirname "$LOG")"
exec > >(tee -a "$LOG") 2>&1
echo "=== installation $(date -Iseconds)"
t0=$(date +%s)

# 1. secrets générés une seule fois, jamais affichés
if [ ! -f "$D/.env" ]; then
  # une base sans son mot de passe : en fabriquer un nouveau la rendrait inaccessible
  if docker volume inspect "${PREFIXE}-postgres-donnees" >/dev/null 2>&1; then
    echo "ÉCHEC : des données de Keycloak existent, mais donnees/$SOLUTION/.env manque. Rien n'a été modifié."
    echo "Restaurer une sauvegarde (service/restaurer.sh), ou tout supprimer avec banc-essai/communs/nettoyer.sh."
    exit 1
  fi
  umask 077
  { echo "KC_DB_PASSWORD=$(openssl rand -hex 24)"
    echo "KC_BOOTSTRAP_ADMIN_PASSWORD=$(openssl rand -hex 12)"; } > "$D/.env"
  # comptes fictifs du manuel
  { echo "GERANTE_MOT_DE_PASSE=$(openssl rand -hex 12)"
    echo "CAMILLE_MOT_DE_PASSE=$(openssl rand -hex 8)"
    echo "NOAH_MOT_DE_PASSE=$(openssl rand -hex 8)"; } > "$D/comptes.env"
  . "$D/.env"; . "$D/comptes.env"
  cat > donnees/IDENTIFIANTS-LOCAUX.txt <<EOT
Keycloak : $URL_UI (comptes fictifs, valables seulement sur cette machine)

Administration ($URL_UI/admin/)
  compte provisoire : installateur   $KC_BOOTSTRAP_ADMIN_PASSWORD
  compte définitif  : gerante        $GERANTE_MOT_DE_PASSE      (à créer au chapitre 03)

Domaine atelier-velo (à créer au chapitre 03)
  camille   $CAMILLE_MOT_DE_PASSE
  noah      $NOAH_MOT_DE_PASSE
EOT
fi

# 2. démarrage, attente
service/demarrer.sh
docker ps --filter "label=com.docker.compose.project=${PREFIXE}-${SOLUTION}" --format '{{.Names}} {{.Ports}}'
echo "durée : $(( $(date +%s) - t0 )) s"
echo "Keycloak est prêt : ouvrir $URL_UI/admin/ ; comptes dans donnees/IDENTIFIANTS-LOCAUX.txt"
