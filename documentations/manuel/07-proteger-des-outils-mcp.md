# 07. Protéger un serveur d'outils MCP

> Ce chapitre apprend à protéger un serveur d'outils MCP selon la règle publique en vigueur, et dit ce que Keycloak n'en couvre pas.
> **Point de départ** : le domaine du chapitre 06 ; deux terminaux dans `banc-essai/exemples`.
> **Durée** : environ 30 minutes. **Avant** : chapitres 05 et 06.

## Ce qu'il faut savoir

**MCP** (Model Context Protocol) est la façon commune de donner des outils à un agent. Un serveur MCP publie des outils ; tout agent qui parle MCP peut les appeler. Ici, deux outils : lire le stock et modifier le stock.

Un serveur ouvert est plus dangereux qu'une page ouverte : ses outils **agissent**.

La spécification MCP en vigueur est celle du [28 juillet 2026](https://modelcontextprotocol.io/specification/latest/basic/authorization). L'autorisation y est facultative, mais recommandée dès que le serveur est joint par HTTP. Elle s'appuie sur OAuth, avec le même partage des rôles qu'au chapitre 05 :

```text
1. le client MCP appelle le serveur d'outils, sans jeton
2. le serveur répond 401 et donne l'adresse de sa fiche
3. la fiche dit quel Keycloak délivre les jetons
4. le client ouvre le navigateur, la personne se connecte
5. le client rappelle le serveur avec un jeton destiné à ce serveur
```

La personne garde la main : l'agent agit en son nom, avec ses droits, pas davantage.

## Le serveur sans protection

**Étape 1. Lancer le serveur ouvert**
*Où* : premier terminal.  

```bash
uv run python 07_outils_ouverts.py
```

*Résultat* : le serveur attend sur `http://127.0.0.1:18503/mcp`.

**Étape 2. Demander la liste des outils sans jeton**
*Où* : second terminal.  
Le script envoie une seule demande avec `curl`, sans jeton, et affiche la réponse complète.

```bash
./10_demander_outils.sh
```

*Résultat* : les deux outils sont décrits à un inconnu, y compris `modifier_stock`. Arrêter le serveur avec Ctrl+C.

## Créer les droits dans Keycloak

Une portée par action : `outils:lire` et `outils:modifier`. Une portée dit ce que **l'application** demande ; le rôle dit ce que **la personne** peut faire. Il faut les deux.

**Étape 1. Créer le rôle de modification**
*Où* : console, domaine `atelier-velo`, menu « Realm roles », bouton « Create role ».  
Nommer le rôle `gestionnaire-stock`. Ne l'attribuer à personne pour l'instant.

*Résultat* : deux rôles existent : `utilisateur-assistant` et `gestionnaire-stock`.

**Étape 2. Créer la portée de lecture**
*Où* : menu « Client scopes », bouton « Create client scope ».  
Écrire `outils:lire`, **activer** « Include in token scope », puis cliquer sur « Save ». La description est facultative.

![création de la portée de lecture](../img/07-proteger-des-outils-mcp/01-portee.png)
*Écran : création de la portée de lecture.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Client scopes » | portées du domaine |
| 2 | « Name » | nom de la portée, lu par le serveur d'outils |
| 3 | « Include in token scope » | coupé au départ ; sans lui, le serveur ne voit pas la portée et refuse tout |
| 4 | « Save » | crée la portée |

*Résultat* : la fiche de la portée s'ouvre.

**Étape 3. Donner le destinataire**
*Où* : fiche de la portée, onglet « Mappers », bouton « Configure a new mapper », ligne « Audience ».  
Comme au chapitre 05, avec l'adresse complète du serveur d'outils.

```text
http://127.0.0.1:18503/mcp
```

![destinataire des jetons du serveur d'outils](../img/07-proteger-des-outils-mcp/02-destinataire.png)
*Écran : destinataire des jetons du serveur d'outils.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Name » | `destinataire` |
| 2 | « Included Custom Audience » | adresse du serveur d'outils, comme le veut la spécification MCP |
| 3 | « Add to access token » | à laisser sur « On » |
| 4 | « Save » | enregistre |

*Résultat* : les jetons portant cette portée visent ce serveur. `aud` contient aussi `account`, la page personnelle de Keycloak, ajoutée d'office.

**Étape 4. Réserver la portée à un rôle**
*Où* : fiche de la portée, onglet « Scope », bouton « Assign role », choix « Realm roles ».  
Cocher `utilisateur-assistant`, puis cliquer sur « Assign ». Sans ce réglage, **tout compte obtient la portée en la demandant**.

![rôle exigé pour obtenir la portée](../img/07-proteger-des-outils-mcp/03-role-exige.png)
*Écran : rôle exigé pour obtenir la portée.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Scope » | rôles qui ouvrent droit à la portée |
| 2 | « utilisateur-assistant » | rôle exigé |

*Résultat* : Keycloak ne donnera pas cette portée à Noah.

**Étape 5. Créer la portée de modification**
*Où* : menu « Client scopes ».  
Refaire les trois étapes précédentes pour `outils:modifier` : même destinataire, mais le rôle exigé est `gestionnaire-stock`. La liste affiche dix lignes par page : utiliser la recherche pour retrouver une portée.

*Résultat* : les deux portées sont prêtes.

## Déclarer le client MCP

**Étape 1. Créer le client**
*Où* : menu « Clients », bouton « Create client ».  
Nommer le client `client-outils`. Sur la deuxième page, **laisser** « Client authentication » coupé et activer « Require PKCE ». Le programme tourne sur l'ordinateur de l'utilisateur : un secret n'y resterait pas secret. **PKCE** le remplace par un code fabriqué à chaque connexion.

![capacités du client MCP](../img/07-proteger-des-outils-mcp/04-client-public.png)
*Écran : capacités du client MCP.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Client authentication » | coupé : client sans secret |
| 2 | « Standard flow » | connexion par le navigateur |
| 3 | « Require PKCE » | exigé par la spécification MCP, avec la méthode « S256 » |
| 4 | « Next » | page suivante |

*Résultat* : la page des adresses s'affiche.

**Étape 2. Donner l'adresse de retour**
*Où* : page 3 de l'assistant, champ « Valid redirect URIs ».  
Écrire l'adresse, puis cliquer sur « Save ».

```text
http://127.0.0.1:18504/callback
```

*Résultat* : le client est créé.

**Étape 3. Permettre les deux portées**
*Où* : fiche de `client-outils`, onglet « Client scopes », bouton « Add client scope ».  
Cocher les deux portées, cliquer sur « Add », puis choisir « Optional » : elles ne sont données que si le client les demande.

![portées permises au client](../img/07-proteger-des-outils-mcp/05-portees-du-client.png)
*Écran : portées permises au client.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « outils:lire » | lecture |
| 2 | « outils:modifier » | modification |
| 3 | « Add » | proposer « Optional » |

*Résultat* : le client peut demander ces deux portées.

## Les lignes ajoutées au serveur

`08_outils_proteges.py` ajoute un vérificateur, presque identique à celui de l'API, avec l'adresse du serveur comme destinataire. Puis il le déclare :

```python
serveur = MCPServer("outils-atelier", token_verifier=Verificateur(), auth=AuthSettings(
    issuer_url=EMETTEUR, resource_server_url=ADRESSE, required_scopes=["outils:lire"],
    scopes_supported=["outils:lire", "outils:modifier"], validate_token_resource=True))
```

Le kit MCP s'occupe du refus et de la fiche publique. Le destinataire est contrôlé par la ligne `audience=ADRESSE` du vérificateur : **le kit ne le fait pas à sa place**. Son option `validate_token_resource`, coupée par défaut dans la version 2.4.1, compare seulement ce que le vérificateur lui rend.

L'outil qui modifie contrôle sa propre portée :

```python
if "outils:modifier" not in get_access_token().scopes:
    raise ToolError("permission « outils:modifier » exigée")
```

## La preuve

**Étape 1. Lancer le serveur protégé**
*Où* : premier terminal.  

```bash
uv run python 08_outils_proteges.py
```

*Résultat* : le serveur attend à la même adresse.

**Étape 2. Refaire la demande sans jeton**
*Où* : second terminal.  

```bash
./10_demander_outils.sh
```

*Résultat* : le code est 401, et la réponse donne l'adresse de la fiche :

```text
www-authenticate: Bearer resource_metadata="http://127.0.0.1:18503/.well-known/oauth-protected-resource/mcp", scope="outils:lire outils:modifier"
```

**Étape 3. Lancer le client en Camille**
*Où* : second terminal.  
Le programme affiche une adresse et attend. L'ouvrir dans une fenêtre de navigation privée **neuve**, puis entrer avec `camille`. Une page de texte annonce la fin : fermer toute la fenêtre privée.

Sans `BROWSER=true`, le programme ouvrirait lui-même le navigateur habituel. Keycloak y reconnaîtrait la dernière personne connectée, et l'essai porterait sur le mauvais compte.

```bash
BROWSER=true uv run python 09_client_outils.py
```

*Résultat* : Camille lit, mais ne modifie pas :

```text
lire_stock → pneu : 12 en stock
modifier_stock → REFUSÉ : Error executing tool modifier_stock: permission « outils:modifier » exigée
```

**Étape 4. Donner le second rôle à Camille**
*Où* : console, menu « Users », `camille`, onglet « Role mapping ».  
Attribuer `gestionnaire-stock`, puis relancer le client, dans une nouvelle fenêtre privée.

*Résultat* : la modification passe :

```text
lire_stock → pneu : 12 en stock
modifier_stock → pneu : 11 en stock
```

**Étape 5. Essayer en Noah**
*Où* : second terminal, connexion dans une nouvelle fenêtre privée.  
Relancer le client et entrer avec `noah`.

*Résultat* : aucun outil n'est atteint :

```text
connexion refusée : A new access token was rejected or has already expired
```

Le message est trompeur. Le jeton n'est pas expiré : Keycloak n'a pas donné les portées à Noah, donc le jeton ne vise pas ce serveur, donc le serveur le refuse.

| Demande au serveur d'outils | Réponse |
|---|---|
| sans jeton | 401, avec l'adresse de la fiche |
| jeton de Camille destiné à l'API du chapitre 05 | 401 |
| jeton pour ce serveur, sans la portée `outils:lire` | 403, « insufficient_scope » |
| Camille, une portée | lit, ne modifie pas |
| Camille, deux portées | lit et modifie |

Arrêter le serveur d'outils avec Ctrl+C.

## Ce que cette protection ne fait pas

Un agent peut être trompé par un texte piégé, glissé dans un document qu'il lit. Le serveur d'outils ne le voit pas : si Camille a donné les deux portées, l'agent trompé peut modifier le stock en son nom. La protection **limite les dégâts aux droits accordés**. D'où trois habitudes :

- ne pas permettre `outils:modifier` au client d'un agent qui ne fait que lire ;
- faire confirmer par la personne chaque action grave ;
- donner aux personnes elles-mêmes le moins de rôles possible.

## Ce que Keycloak ne couvre pas entièrement

Keycloak 26.8.4 annonce lui-même la spécification du 28 juillet 2026 comme prise en charge **à titre expérimental** ; seule celle du 26 mars 2025 est dite « Supported » ([guide officiel](https://www.keycloak.org/securing-apps/mcp-authz-server)).

| Demande de la spécification | Keycloak 26.8.4, réglage normal | Conséquence |
|---|---|---|
| fiche publique du serveur d'autorisation | oui | rien à faire |
| PKCE avec S256 | oui | à exiger dans chaque client sans secret |
| le serveur d'autorisation rappelle son adresse en renvoyant le code, pour que le client sache qui répond | oui | rien à faire |
| le client indique le serveur visé (`resource`) ; le jeton est limité à ce serveur | **paramètre ignoré** | le destinataire s'écrit avec une portée, comme ci-dessus |
| client reconnu par un document publié à son adresse (CIMD, conseillé) | **non** | chaque client se déclare à la main |
| inscription automatique des clients (facultative, en voie d'abandon) | présente, fermée aux inconnus | à laisser fermée |
| adresse HTTPS | à installer soi-même | indispensable hors de l'ordinateur |

Les deux manques ont une version expérimentale, à activer au démarrage avec `--features=resource-indicators,cimd`. Essayées sur une instance à part, elles fonctionnent : un jeton demandé pour une autre adresse est refusé (`invalid_target`), et un client jamais déclaré a pu se connecter grâce à son document. « Expérimental » veut dire que le comportement peut changer sans préavis : à réserver aux essais.

En pratique, **pour des clients connus d'avance**, les réglages de ce chapitre suffisent. Pour ouvrir un serveur d'outils à des agents inconnus, Keycloak n'est pas encore prêt sans ces fonctions expérimentales.

---

*Version décrite : Keycloak 26.8.4, essais du 24 décembre 2026. Détails et preuves : [rapport d'essais](../annexes/A6-rapport-d-essais.md).*
