# A3. Automatiser

> **Objet** : programmes du dépôt et adresses utiles de Keycloak.
> **Prérequis** : chapitre 05 ; `uv sync`.
> **Version décrite** : Keycloak 26.8.4, PostgreSQL 18.7, essais du 24 décembre 2026
> **Statut des informations** : [Vérifié] essai exécuté dans ce dépôt ; [Source] documentation citée ; [Estimation] calcul ou jugement ; [À tester] non essayé
> **Précautions** : l'API d'administration peut tout effacer ; ses jetons ne vivent qu'une minute.

## Sommaire

- [Adresses d'un domaine](#adresses-dun-domaine)
- [Créer le domaine par programme](#créer-le-domaine-par-programme)
- [Programmes du dépôt](#programmes-du-dépôt)
- [Dépannage](#dépannage)
- [Sources](#sources)

## Adresses d'un domaine

Préfixe : `http://127.0.0.1:18480/realms/atelier-velo`. [Vérifié]

| Adresse | Rôle |
|---|---|
| `/.well-known/openid-configuration` | fiche du domaine ; une application y trouve toutes les autres adresses |
| `/protocol/openid-connect/auth` | connexion par le navigateur |
| `/protocol/openid-connect/token` | échange d'un code ou d'un secret contre un jeton |
| `/protocol/openid-connect/certs` | clés publiques |
| `/protocol/openid-connect/token/introspect` | question : ce jeton est-il encore valable ? |
| `/account/` | page personnelle |

La fiche au format RFC 8414, demandée par les clients MCP, est à `http://127.0.0.1:18480/.well-known/oauth-authorization-server/realms/atelier-velo`. [Vérifié]

## Créer le domaine par programme

[`service/configurer.py`](../../service/configurer.py) crée par l'API d'administration tout ce que les chapitres 03 à 07 font à la souris. Il peut être relancé : il ne crée que ce qui manque. [Vérifié]

```bash
uv run python service/configurer.py
```

Deux pièges rencontrés [Vérifié] :

- un client créé par l'API sans `"publicClient": false` n'a pas de secret ;
- après la création d'un domaine, il faut un nouveau jeton d'administration : l'ancien n'a pas de droit dessus.

## Programmes du dépôt

| Programme | Rôle |
|---|---|
| `banc-essai/exemples/lancer_tous.sh` | rejoue les exemples sans navigateur |
| `banc-essai/keycloak/essai_protection.py` | 16 vérifications des accès permis et refusés |
| `banc-essai/keycloak/essai_mcp.py` | 11 vérifications de l'autorisation MCP |
| `banc-essai/keycloak/essai_erreurs.py` | les erreurs du chapitre 08 |
| `banc-essai/keycloak/essai_exploitation.sh` | installation neuve, sauvegarde, restauration, mise à jour |
| `banc-essai/keycloak/essai_complements.py` | secret régénéré, arrêt de Keycloak, compte de secours, rôles limités |
| `banc-essai/keycloak/essai_arret.py` | durée pendant laquelle l'API tient sans Keycloak |
| `banc-essai/keycloak/essai_https.py` | HTTPS derrière Caddy, console fermée au public |
| `banc-essai/keycloak/banc.py` | mesures |
| `banc-essai/keycloak/captures/manuel.py` | parcours à la souris et captures |

## Dépannage

| Signe | Cause | Remède |
|---|---|---|
| 401 de l'API d'administration en cours de programme | jeton d'administration expiré | redemander un jeton |
| connexion par mot de passe refusée au programme (`directAccessGrantsEnabled`) | connexion par mot de passe depuis un programme : coupée, à juste titre | passer par le navigateur, ou par un compte de service |

## Sources

- [API d'administration](https://www.keycloak.org/docs-api/latest/rest-api/index.html), [protéger une application](https://www.keycloak.org/guides#securing-apps)
