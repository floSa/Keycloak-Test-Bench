# 05. Protéger une API

> Ce chapitre apprend à faire vérifier un jeton et un rôle par une API FastAPI.
> **Point de départ** : la page Streamlit protégée du chapitre 04, arrêtée ; deux terminaux dans `banc-essai/exemples`.
> **Durée** : environ 20 minutes. **Avant** : chapitre 04.

## Ce qu'il faut savoir

L'agent passe maintenant derrière une **API** : une adresse que des programmes appellent. La page ne parle plus à l'agent ; elle interroge l'API, avec le jeton de la personne connectée.

```text
navigateur ──> page Streamlit ──(jeton de Camille)──> API ──> agent
                     │                                 │
                     └──────── Keycloak ───────────────┘
                       donne les jetons, publie les clés qui les vérifient
```

Le jeton est un texte signé, au format **JWT**. Voici l'essentiel de celui de Camille, une fois ce chapitre terminé :

```text
iss                : http://127.0.0.1:18480/realms/atelier-velo   qui l'a émis
aud                : api-assistant, account                       à qui il est destiné
azp                : interface-atelier                            quelle application l'a demandé
preferred_username : camille                                      qui se présente
realm_access.roles : utilisateur-assistant, ...                   ses rôles
exp                : 5 minutes après l'émission                   fin de validité
```

N'importe qui peut **lire** un jeton : il n'est pas chiffré. Personne ne peut le **modifier** : la signature ne correspondrait plus. L'API vérifie cette signature avec les clés publiques de Keycloak, sans l'appeler à chaque demande.

L'API répond par deux refus différents :

| Code | Sens |
|---|---|
| 401 | jeton absent, faux, expiré ou destiné à une autre application : « qui est-ce ? » |
| 403 | personne reconnue, mais sans le rôle : « pas le droit » |

## L'API sans protection

**Étape 1. Lancer l'API ouverte**
*Où* : premier terminal, dossier `banc-essai/exemples`.  

```bash
uv run uvicorn 03_api_ouverte:app --port 18502
```

*Résultat* : l'API attend sur `http://127.0.0.1:18502`.

**Étape 2. L'interroger sans rien prouver**
*Où* : second terminal, même dossier.  

```bash
curl -s http://127.0.0.1:18502/question -H 'Content-Type: application/json' -d '{"question": "Combien de pneus ?"}'
```

*Résultat* : le stock est donné au premier venu :

```text
{"reponse":"pneu : 12 en stock"}
```

Arrêter l'API avec Ctrl+C.

## Les lignes ajoutées

Tout est dans `04_api_protegee.py`, cité ici sans ses commentaires. D'abord, **qui** se présente :

```python
EMETTEUR = "http://127.0.0.1:18480/realms/atelier-velo"
CLES = jwt.PyJWKClient(f"{EMETTEUR}/protocol/openid-connect/certs")

def verifier(entete: Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())]) -> dict:
    try:
        return jwt.decode(
            entete.credentials,
            CLES.get_signing_key_from_jwt(entete.credentials),
            algorithms=["RS256"],
            issuer=EMETTEUR,
            audience="api-assistant",
            options={"require": ["exp", "iss", "aud", "sub"]},
        )
    except jwt.PyJWKClientConnectionError:
        raise HTTPException(503, "Keycloak injoignable")
    except jwt.PyJWTError as e:
        raise HTTPException(401, f"jeton refusé : {e}", {"WWW-Authenticate": "Bearer"})
```

| Ligne | Ce qu'elle empêche |
|---|---|
| `algorithms=["RS256"]` | un jeton qui choisirait lui-même une signature faible |
| `issuer=EMETTEUR` | un jeton d'un autre domaine ou d'un autre Keycloak |
| `audience="api-assistant"` | un jeton obtenu par une autre application |
| `require` | un jeton où il manque la date de fin ou le destinataire |

Ensuite, **ce que la personne peut faire** :

```python
def exiger(role: str):
    def controle(jeton: Annotated[dict, Depends(verifier)]) -> dict:
        if role not in jeton.get("realm_access", {}).get("roles", []):
            raise HTTPException(403, f"rôle « {role} » exigé")
        return jeton
    return controle

@app.post("/question")
def question(q: Question, jeton: Annotated[dict, Depends(exiger("utilisateur-assistant"))]):
    return {"reponse": repondre(q.question), "pour": jeton["preferred_username"]}
```

L'API connaît maintenant le nom de la personne : elle peut l'écrire dans son journal.

Côté page, `05_interface_vers_api.py` remplace l'appel direct à l'agent par un appel à l'API :

```python
reponse = httpx.post("http://127.0.0.1:18502/question", json={"question": question},
                     headers={"Authorization": f"Bearer {st.user.tokens['access']}"})
```

## La première preuve : sans jeton

**Étape 1. Lancer l'API protégée**
*Où* : premier terminal.  

```bash
uv run uvicorn 04_api_protegee:app --port 18502
```

*Résultat* : l'API attend.

**Étape 2. Refaire la même demande**
*Où* : second terminal.  
L'option `-i` affiche aussi le code de la réponse.

```bash
curl -si http://127.0.0.1:18502/question -H 'Content-Type: application/json' -d '{"question": "Combien de pneus ?"}'
```

*Résultat* : la demande est refusée, avec le code 401. Un jeton inventé est refusé de la même façon.

```text
{"detail":"Not authenticated"}
```

## Le piège : même Camille est refusée

**Étape 1. Lancer la page reliée à l'API**
*Où* : second terminal, puis navigateur à l'adresse `http://127.0.0.1:18501`.  
Se connecter en Camille et poser la question. Si la page affiche déjà « Connecté », se déconnecter d'abord.

```bash
uv run streamlit run 05_interface_vers_api.py --server.address 127.0.0.1 --server.port 18501
```

![jeton de Camille refusé par l'API](../img/05-proteger-une-api/01-jeton-refuse.png)
*Écran : jeton de Camille refusé par l'API.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | message de refus | l'API a répondu 401 |

*Résultat* : Camille a le bon rôle, et pourtant elle est refusée.

L'API a raison. Par défaut, le jeton de Keycloak ne dit pas qu'il est destiné à cette API : `aud` contient seulement `account`. Beaucoup de tutoriels suppriment alors la vérification du destinataire. Le chapitre 08 montre ce que cela coûte. La bonne réponse est de faire écrire le destinataire par Keycloak.

## Écrire le destinataire dans le jeton

Une **portée** (« client scope » à l'écran) est un paquet d'informations qu'une application peut demander pour ses jetons.

**Étape 1. Créer la portée**
*Où* : console d'administration, domaine `atelier-velo`, menu « Client scopes », bouton « Create client scope ».  
Écrire `api-assistant`, puis cliquer sur « Save ». La description est facultative.

![création de la portée](../img/05-proteger-une-api/02-nouvelle-portee.png)
*Écran : création de la portée.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Client scopes » | portées du domaine |
| 2 | « Name » | nom de la portée |
| 3 | « Save » | crée la portée |

*Résultat* : la fiche de la portée s'ouvre.

**Étape 2. Choisir le type d'information**
*Où* : fiche de la portée, onglet « Mappers », bouton « Configure a new mapper ».  
Cliquer sur la ligne « Audience ». Un « mapper » écrit une information dans le jeton ; « Audience » écrit le destinataire.

![types d'informations](../img/05-proteger-une-api/03-type.png)
*Écran : types d'informations.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Audience » | destinataire du jeton |

*Résultat* : le formulaire du destinataire s'affiche.

**Étape 3. Donner le destinataire**
*Où* : formulaire du « mapper ».  
Écrire `destinataire` comme nom, et `api-assistant` dans « Included Custom Audience ». C'est exactement la valeur de `audience=` dans l'API. Cliquer sur « Save ».

![destinataire du jeton](../img/05-proteger-une-api/04-destinataire.png)
*Écran : destinataire du jeton.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Name » | nom libre |
| 2 | « Included Custom Audience » | valeur écrite dans `aud` |
| 3 | « Add to access token » | à laisser sur « On » |
| 4 | « Save » | enregistre |

*Résultat* : la portée sait écrire le destinataire.

**Étape 4. Donner la portée à la page**
*Où* : menu « Clients », `interface-atelier`, onglet « Client scopes », bouton « Add client scope ».  
Cocher `api-assistant`, cliquer sur « Add », puis choisir « Default » : la portée sera toujours présente.

![ajout de la portée au client](../img/05-proteger-une-api/05-ajouter-la-portee.png)
*Écran : ajout de la portée au client.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « api-assistant » | portée à cocher |
| 2 | « Add » | propose « Default » (toujours) ou « Optional » (sur demande) |

*Résultat* : les prochains jetons de la page seront destinés à l'API.

## La seconde preuve : Camille et Noah

**Étape 1. Revenir en Camille**
*Où* : navigateur, adresse `http://127.0.0.1:18501`.  
Se déconnecter, se reconnecter en Camille, poser la question. L'ancien jeton ne change pas : il en faut un nouveau.

![Camille obtient sa réponse](../img/05-proteger-une-api/06-camille.png)
*Écran : Camille obtient sa réponse.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Connecté : Camille Martin » | personne connectée |
| 2 | réponse | donnée par l'API |

*Résultat* : l'API répond.

**Étape 2. Essayer en Noah**
*Où* : même page.  
Se déconnecter, se reconnecter en Noah, poser la même question.

![Noah est refusé par l'API](../img/05-proteger-une-api/07-noah.png)
*Écran : Noah est refusé par l'API.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Connecté : Noah Petit » | la connexion réussit : le compte existe |
| 2 | message de refus | l'API a répondu 403 : il manque le rôle |

*Résultat* : Noah est reconnu, mais refusé. Le contrôle est dans l'API : même en contournant la page, Noah n'obtient rien.

## Résumé des essais

| Demande | Réponse de l'API |
|---|---|
| sans jeton | 401 |
| texte inventé | 401, « jeton refusé : Not enough segments » |
| jeton modifié | 401, « Signature verification failed » |
| Noah, sans le rôle | 403, « rôle « utilisateur-assistant » exigé » |
| Camille, avec le rôle | 200, « pneu : 12 en stock » |

Arrêter la page et l'API avec Ctrl+C, chacune dans son terminal.

---

*Version décrite : Keycloak 26.8.4, essais du 24 décembre 2026. Détails et preuves : [rapport d'essais](../annexes/A6-rapport-d-essais.md).*
