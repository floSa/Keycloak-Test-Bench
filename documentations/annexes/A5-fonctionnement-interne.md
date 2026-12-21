# A5. Fonctionnement interne

> **Objet** : chemin d'une connexion, contenu des jetons, couverture détaillée de l'autorisation MCP.
> **Prérequis** : chapitres 05 et 07.
> **Version décrite** : Keycloak 26.8.4, PostgreSQL 18.7, essais du 24 décembre 2026
> **Statut des informations** : [Vérifié] essai exécuté dans ce dépôt ; [Source] documentation citée ; [Estimation] calcul ou jugement ; [À tester] non essayé
> **Précautions** : les fonctions dites expérimentales de Keycloak peuvent changer sans préavis.

## Sommaire

- [Services et ports](#services-et-ports)
- [Chemin d'une demande](#chemin-dune-demande)
- [Portée et rôle](#portée-et-rôle)
- [Autorisation MCP, point par point](#autorisation-mcp-point-par-point)
- [Dépannage](#dépannage)
- [Sources](#sources)

## Services et ports

| Port sur `127.0.0.1` | Service |
|---|---|
| 18480 | Keycloak |
| 18501 | page Streamlit |
| 18502 | API de l'agent |
| 18503 | serveur d'outils MCP |
| 18504 | retour de connexion du client MCP |
| 18481 | instance d'essai, seulement pendant les essais |

## Chemin d'une demande

```mermaid
sequenceDiagram
    participant N as Navigateur
    participant S as Page Streamlit
    participant K as Keycloak
    participant A as API
    N->>S: ouvrir la page
    S->>N: aller chez Keycloak
    N->>K: nom et mot de passe
    K->>N: retour avec un code
    N->>S: code
    S->>K: code et secret du client
    K->>S: jetons
    S->>A: question et jeton
    A->>K: clés publiques (première fois)
    A->>S: réponse, 401 ou 403
```

## Portée et rôle

| Question | Mécanisme | Où c'est vérifié |
|---|---|---|
| que demande l'application ? | portée | dans Keycloak, puis dans le serveur d'outils |
| que peut faire la personne ? | rôle | dans l'API ; ou dans Keycloak, par l'onglet « Scope » d'une portée |

Une portée sans rôle exigé est donnée à tout compte qui la demande. Avec un rôle exigé, Keycloak l'omet sans erreur : le jeton est délivré, mais sans la portée ni son destinataire. Noah reçoit alors un jeton destiné à `account` seulement. [Vérifié : [`essai-protection-2026-12-24.txt`](../../banc-essai/resultats/keycloak/essai-protection-2026-12-24.txt)]

Si Keycloak ne répond pas, l'API rend 503, mais le serveur d'outils rend 401 : l'accès reste fermé, le message est moins juste. [Estimation]

## Autorisation MCP, point par point

Spécification du 28 juillet 2026. [Source : [autorisation](https://modelcontextprotocol.io/specification/latest/basic/authorization)] Essais : [`essai-mcp-2026-12-24.txt`](../../banc-essai/resultats/keycloak/essai-mcp-2026-12-24.txt).

| Point | Qui | Exigence | Constat |
|---|---|---|---|
| fiche du serveur d'outils (RFC 9728) | serveur d'outils | obligatoire | fournie par le kit Python [Vérifié] |
| destinataire du jeton contrôlé | serveur d'outils | obligatoire | fait par le code de l'exemple (`audience=`) ; l'option `validate_token_resource` du kit, coupée par défaut, ne le remplace pas [Vérifié] |
| 401 avec `WWW-Authenticate` | serveur d'outils | obligatoire | conforme [Vérifié] |
| 403 quand une portée manque | serveur d'outils | conseillé | conforme pour `outils:lire` ; pour `outils:modifier`, l'exemple rend une erreur d'outil [Vérifié] |
| fiche du serveur d'autorisation (RFC 8414 ou OpenID) | Keycloak | obligatoire | les deux répondent [Vérifié] |
| PKCE S256 | client et Keycloak | obligatoire | annoncé ; `plain` l'est aussi, d'où « Require PKCE » [Vérifié] |
| émetteur dans la réponse (RFC 9207) | Keycloak | conseillé | annoncé [Vérifié] |
| paramètre `resource` (RFC 8707) | client et Keycloak | le client doit l'envoyer | ignoré par Keycloak en réglage normal [Vérifié] ; pris en compte avec `resource-indicators`, expérimental [Vérifié] |
| client par document (CIMD) | Keycloak | conseillé | absent en réglage normal ; fonctionne avec `cimd`, expérimental, et une règle de domaine [Vérifié] |
| inscription automatique (RFC 7591) | Keycloak | facultatif, en voie d'abandon | présente ; un inconnu reçoit 403, « Host not trusted » [Vérifié] |
| HTTPS | Keycloak | obligatoire hors de la machine | connexion et jetons essayés derrière Caddy ; le client MCP ne l'a pas été [Vérifié] |

Avec `resource-indicators`, le jeton ne contient plus que la ressource demandée dans `aud`, sans `account`. Une ressource inconnue donne `invalid_target`. [Vérifié]

Avec `cimd`, l'essai a dû autoriser les adresses HTTP et locales, puisque tout tourne sur la même machine. En service, ces deux tolérances sont à refuser. À la première connexion, Keycloak demande l'accord de la personne. [Vérifié]

La spécification ne décrit pas l'accès d'un programme sans utilisateur à un serveur d'outils : ce cas relève d'extensions, non lues ici. [À tester]

## Dépannage

| Signe | Cause | Remède |
|---|---|---|
| `invalid_target` | ressource demandée inconnue, avec `resource-indicators` | déclarer le serveur d'outils comme client, avec son adresse |
| la page de fin du client MCP reste ouverte | simple texte | la fermer |

## Sources

- MCP : [autorisation](https://modelcontextprotocol.io/specification/latest/basic/authorization)
- Keycloak : [serveur d'autorisation pour MCP](https://www.keycloak.org/securing-apps/mcp-authz-server)
- Streamlit : [authentification](https://docs.streamlit.io/develop/concepts/connections/authentication)
