# 06. Donner une identité à un programme

> Ce chapitre apprend à faire appeler l'API par un programme, sans personne devant l'écran.
> **Point de départ** : la portée `api-assistant` du chapitre 05 ; deux terminaux dans `banc-essai/exemples`.
> **Durée** : environ 10 minutes. **Avant** : chapitre 05.

## Ce qu'il faut savoir

Un rapport lancé chaque nuit interroge l'API. Personne n'est là pour écrire un mot de passe. Prêter le compte de Camille serait une erreur : le programme aurait tous ses droits, et le journal accuserait Camille.

Le programme reçoit donc **sa propre identité** : un client Keycloak, avec un secret. Il échange ce secret contre un jeton à son nom. Cet échange s'appelle « client credentials » dans OAuth 2.0. Keycloak crée derrière lui un **compte de service**, à qui l'on donne des rôles comme à une personne.

## Sans identité

**Étape 1. Lancer l'API protégée**
*Où* : premier terminal, dossier `banc-essai/exemples`.  

```bash
uv run uvicorn 04_api_protegee:app --port 18502
```

*Résultat* : l'API attend. Sans jeton, elle répond 401 : c'est la preuve du chapitre 05, valable aussi pour un programme.

## Créer l'identité

**Étape 1. Créer le client**
*Où* : console, domaine `atelier-velo`, menu « Clients », bouton « Create client ».  
Nommer le client `rapport-nocturne`, cliquer sur « Next ». Sur la deuxième page, activer « Client authentication », **décocher** « Standard flow », cocher « Service account roles ». Cliquer sur « Next », puis sur « Save » sans rien écrire sur la troisième page.

![capacités du programme](../img/06-programme-sans-utilisateur/01-capacites.png)
*Écran : capacités du programme.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Client authentication » | le programme prouve son identité par un secret |
| 2 | « Standard flow » | décoché : aucune connexion par navigateur |
| 3 | « Service account roles » | crée le compte de service du programme |
| 4 | « Next » | page suivante |

*Résultat* : la fiche du client s'ouvre.

**Étape 2. Copier le secret**
*Où* : fiche de `rapport-nocturne`, onglet « Credentials ».  
Cliquer sur l'icône de copie.

![secret du programme](../img/06-programme-sans-utilisateur/02-secret.png)
*Écran : secret du programme.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Credentials » | secret du client |
| 2 | icône de copie | copie le secret |

*Résultat* : le secret est dans le presse-papiers.

**Étape 3. Ranger le secret**
*Où* : second terminal, dossier `banc-essai/exemples`.  
Copier le modèle, puis remplacer « à-remplacer » par le secret, dans le fichier `.env`. Ce fichier est ignoré par git.

```bash
cp .env.example .env
```

*Résultat* : le secret est hors du programme.

**Étape 4. Donner la portée**
*Où* : fiche de `rapport-nocturne`, onglet « Client scopes », bouton « Add client scope ».  
Refaire le geste du chapitre 05 : cocher `api-assistant`, « Add », « Default ».

*Résultat* : les jetons du programme seront destinés à l'API.

## Les lignes du programme

L'API ne change pas. Dans `06_programme.py`, une seule demande suffit pour obtenir un jeton :

```python
jeton = httpx.post(f"{DOMAINE}/protocol/openid-connect/token",
                   data={"grant_type": "client_credentials"},
                   auth=("rapport-nocturne", os.environ["RAPPORT_SECRET"]))
```

## La preuve

**Étape 1. Lancer le programme sans rôle**
*Où* : second terminal.  

```bash
uv run --env-file .env python 06_programme.py
```

*Résultat* : le jeton est obtenu, mais l'API refuse les trois questions avec le code 403 : le programme est connu, sans droit.

**Étape 2. Donner le rôle au programme**
*Où* : fiche de `rapport-nocturne`, onglet « Service account roles », bouton « Assign role », choix « Realm roles ».  
Cocher `utilisateur-assistant`, puis cliquer sur « Assign ».

![rôle du compte de service](../img/06-programme-sans-utilisateur/03-role-du-programme.png)
*Écran : rôle du compte de service.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « utilisateur-assistant » | rôle exigé par l'API |
| 2 | « Assign » | attribue le rôle |

*Résultat* : le programme a le même droit que Camille, et rien d'autre.

**Étape 3. Relancer le programme**
*Où* : second terminal.  

```bash
uv run --env-file .env python 06_programme.py
```

*Résultat* : les trois réponses arrivent, au nom du programme :

```text
jeton obtenu, valable 300 secondes
200 {'reponse': 'pneu : 12 en stock', 'pour': 'service-account-rapport-nocturne'}
200 {'reponse': 'chaîne : 3 en stock', 'pour': 'service-account-rapport-nocturne'}
200 {'reponse': 'selle : 0 en stock', 'pour': 'service-account-rapport-nocturne'}
```

Avec un mauvais secret, Keycloak ne donne aucun jeton : il répond 401, « Invalid client or Invalid client credentials ».

Arrêter l'API avec Ctrl+C.

## Bonnes habitudes

- Un client par programme. Si un secret fuit, un seul programme est à couper.
- Le jeton dure 5 minutes. Un programme plus long en redemande un ; il ne garde pas le premier.
- Pour changer un secret : onglet « Credentials », bouton « Regenerate ». L'ancien ne marche plus.

---

*Version décrite : Keycloak 26.8.4, essais du 24 décembre 2026. Détails et preuves : [rapport d'essais](../annexes/A6-rapport-d-essais.md).*
