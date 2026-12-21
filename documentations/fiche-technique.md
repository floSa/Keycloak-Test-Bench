# Fiche technique

## Images

| Image | Version | Empreinte | Licence |
|---|---|---|---|
| `quay.io/keycloak/keycloak` | 26.8.4 | `d6fa62cdbf02…` | Apache 2.0 |
| `postgres` | 18.7-alpine3.25 | `8b91ad9fee48…` | PostgreSQL |
| `quay.io/keycloak/keycloak`, essai de mise à jour seulement | 26.7.5 | `37dbaf6f0722…` | Apache 2.0 |
| `caddy`, essai HTTPS seulement | 2.11.9-alpine | `003a97808e78…` | Apache 2.0 |

Keycloak ne fournit pas de fichier Compose de production : `service/compose.yml` est écrit d'après ses guides.

## Bibliothèques Python

| Bibliothèque | Version | Licence | Rôle |
|---|---|---|---|
| streamlit | 1.69.0 | Apache 2.0 | page |
| authlib | 1.10.0 | BSD 3 clauses | connexion de Streamlit |
| fastapi, uvicorn | 0.168.4, 0.58.0 | MIT, BSD 3 clauses | API |
| pyjwt | 2.15.1 | MIT | vérification des jetons |
| mcp | 2.4.1 | MIT | serveur et client d'outils |
| httpx | 0.29.0 | BSD 3 clauses | appels HTTP |
| playwright | 1.66.0 | Apache 2.0 | captures |

Source de vérité : `pyproject.toml` et `uv.lock`.

## Réglages

| Réglage | Valeur | Fichier |
|---|---|---|
| Adresse | `http://127.0.0.1:18480` | `banc-essai/communs/banc.env` |
| Mode | `start`, HTTP permis | `service/compose.yml` |
| Durée d'un jeton | 5 minutes, valeur de départ | domaine `atelier-velo` |
| Secrets | fabriqués à l'installation | `donnees/keycloak/.env` |

Architecture : [annexe A5](annexes/A5-fonctionnement-interne.md).
