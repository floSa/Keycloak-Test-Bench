# Banc d'essai

Keycloak doit être en marche et configuré (`service/installer.sh`, puis `uv run python service/configurer.py`). Les commandes partent de la racine du dépôt.

| Essai | Commande | Durée |
|---|---|---|
| exemples sans navigateur | `banc-essai/exemples/lancer_tous.sh` | 15 s |
| accès permis et refusés | `uv run python banc-essai/keycloak/essai_protection.py` | 1 min |
| autorisation MCP | `uv run python banc-essai/keycloak/essai_mcp.py` | 1 min |
| erreurs coûteuses | `uv run python banc-essai/keycloak/essai_erreurs.py` | 2 à 3 min |
| exploitation, dans un clone neuf | `banc-essai/keycloak/essai_exploitation.sh` | 5 min |
| compléments ; arrête et relance Keycloak | `uv run python banc-essai/keycloak/essai_complements.py` | 3 min |
| HTTPS derrière Caddy | `uv run python banc-essai/keycloak/essai_https.py` | 1 min |
| arrêt de Keycloak ; l'arrête 4 minutes | `uv run python banc-essai/keycloak/essai_arret.py` | 6 min |
| mesures | `uv run python banc-essai/keycloak/banc.py` | 1 min 30 |
| captures d'écran | `uv run python banc-essai/keycloak/captures/manuel.py` | installation neuve, sans `configurer.py` |

Les captures demandent aussi le navigateur de Playwright : `uv run playwright install chromium`.

L'essai HTTPS télécharge l'image officielle `caddy`. L'essai d'exploitation télécharge l'image 26.7.5 et teste le dernier commit, pas les fichiers modifiés. Les instances d'essai portent le nom `banc-kc-essai` et sont supprimées à la fin. Un seul essai à la fois.

Résultats bruts : `banc-essai/resultats/keycloak/`. Contrôle de la documentation : `uv run python banc-essai/communs/verifier_docs.py`.
