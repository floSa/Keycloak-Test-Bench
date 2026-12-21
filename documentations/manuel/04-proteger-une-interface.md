# 04. Protéger une interface Streamlit

> Ce chapitre apprend à fermer une page Streamlit à toute personne qui n'a pas de compte.
> **Point de départ** : le domaine `atelier-velo`, avec Camille et Noah ; un terminal dans le dossier du dépôt.
> **Durée** : environ 15 minutes. **Avant** : chapitre 03.

## Ce qu'il faut savoir

Ce chapitre et les trois suivants protègent la même application IA, morceau par morceau : la page, l'API, un programme, un serveur d'outils. Chacun montre l'application ouverte, les lignes ajoutées, puis la preuve du refus.

Voici ce qui se passe quand une personne clique sur « Se connecter » :

```text
1. la page Streamlit envoie le navigateur vers Keycloak
2. la personne donne son mot de passe à Keycloak, jamais à Streamlit
3. Keycloak renvoie le navigateur vers Streamlit, avec un code à usage unique
4. Streamlit échange ce code, et son propre secret, contre les jetons
5. Streamlit garde l'identité dans un cookie et affiche la page
```

Un **cookie** est une petite donnée que le navigateur garde et renvoie à chaque visite.

Keycloak appelle **client** toute application qui lui fait confiance : ici, la page Streamlit. L'**adresse de retour** de l'étape 3 est déclarée à l'avance ; Keycloak refuse toute autre adresse.

## La page sans protection

**Étape 1. Lancer la page ouverte**
*Où* : terminal, dossier du dépôt.  
Toutes les commandes des exemples partent du dossier `banc-essai/exemples`.

```bash
cd banc-essai/exemples
```

```bash
uv run streamlit run 01_interface_ouverte.py --server.address 127.0.0.1 --server.port 18501
```

*Résultat* : le terminal reste occupé par la page. L'arrêter plus tard avec Ctrl+C.

**Étape 2. Poser une question**
*Où* : navigateur, adresse `http://127.0.0.1:18501`.  
Écrire « Combien de pneus ? », puis Entrée.

![page sans protection](../img/04-proteger-une-interface/01-ouverte.png)
*Écran : page sans protection.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | réponse | l'agent répond sans savoir à qui |
| 2 | champ de question | ouvert à tous |

*Résultat* : « pneu : 12 en stock ». Aucune identité n'a été demandée. Arrêter la page avec Ctrl+C.

## Déclarer la page dans Keycloak

**Étape 1. Ouvrir la liste des clients**
*Où* : console d'administration (`http://127.0.0.1:18480/admin/`), compte `gerante`, domaine `atelier-velo`, menu « Clients ».  
Pour choisir le domaine : menu « Manage realms », puis `atelier-velo`. Cliquer ensuite sur « Create client ».

![liste des clients](../img/04-proteger-une-interface/02-clients.png)
*Écran : liste des clients.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Clients » | applications du domaine ; les six présentes au départ appartiennent à Keycloak |
| 2 | « Create client » | ouvre l'assistant en trois pages |

*Résultat* : la page « General settings » s'affiche.

**Étape 2. Nommer le client**
*Où* : assistant « Create client », page 1.  
Écrire `interface-atelier`, puis cliquer sur « Next ».

![nom du client](../img/04-proteger-une-interface/03-nouveau-client.png)
*Écran : nom du client.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Client ID » | nom que l'application donnera à Keycloak |
| 2 | « Next » | page suivante |

*Résultat* : la page « Capability config » s'affiche.

**Étape 3. Choisir le mode de connexion**
*Où* : assistant, page 2.  
Activer « Client authentication ». Laisser « Standard flow » coché, puis cliquer sur « Next ».

![capacités du client](../img/04-proteger-une-interface/04-capacites.png)
*Écran : capacités du client.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Client authentication » | l'application a son propre secret ; possible parce que Streamlit tourne sur un serveur, hors de portée des visiteurs |
| 2 | « Standard flow » | connexion par le navigateur, décrite plus haut |
| 3 | « Next » | page suivante |

*Résultat* : la page « Login settings » s'affiche.

**Étape 4. Donner l'adresse de retour**
*Où* : assistant, page 3.  
Écrire l'adresse complète, sans étoile, puis cliquer sur « Save ».

```text
http://127.0.0.1:18501/oauth2callback
```

![adresse de retour](../img/04-proteger-une-interface/05-adresse-de-retour.png)
*Écran : adresse de retour.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Valid redirect URIs » | seule adresse où Keycloak renverra le navigateur ; `/oauth2callback` est imposé par Streamlit |
| 2 | « Save » | crée le client |

*Résultat* : la fiche du client s'ouvre.

**Étape 5. Copier le secret**
*Où* : fiche du client, onglet « Credentials ».  
Cliquer sur l'icône de copie.

![secret du client](../img/04-proteger-une-interface/06-secret.png)
*Écran : secret du client.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Credentials » | secret de l'application |
| 2 | icône de copie | copie le secret sans l'afficher |

*Résultat* : le secret est dans le presse-papiers. Il servira plus bas ; le même bouton permet de le recopier.

## Régler Streamlit

**Étape 1. Créer le fichier de secrets**
*Où* : terminal, dossier `banc-essai/exemples`.  

```bash
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
```

Fabriquer aussi une suite au hasard, qui signera le cookie :

```bash
openssl rand -hex 32
```

*Résultat* : un fichier `secrets.toml` à compléter, ignoré par git.

**Étape 2. Remplir le fichier**
*Où* : éditeur de texte, fichier `banc-essai/exemples/.streamlit/secrets.toml`.  
Remplacer les deux valeurs « à-remplacer » : `cookie_secret` par la suite au hasard, `client_secret` par le secret, à recopier dans Keycloak.

```toml
[auth]
redirect_uri = "http://127.0.0.1:18501/oauth2callback"
cookie_secret = "à-remplacer"
client_id = "interface-atelier"
client_secret = "à-remplacer"
server_metadata_url = "http://127.0.0.1:18480/realms/atelier-velo/.well-known/openid-configuration"
expose_tokens = ["access"]
```

`server_metadata_url` est la fiche publique du domaine : Streamlit y lit toutes les autres adresses. `expose_tokens` servira au chapitre 05.

*Résultat* : Streamlit sait à qui demander l'identité.

## Les lignes ajoutées

Six lignes de `02_interface_protegee.py` séparent la page ouverte de la page protégée :

```python
if not st.user.is_logged_in:
    st.write("Cette page est réservée à l'équipe.")
    st.button("Se connecter", on_click=st.login)
    st.stop()

st.sidebar.write(f"Connecté : {st.user.name}")
st.sidebar.button("Se déconnecter", on_click=st.logout)
```

`st.stop()` est la ligne qui protège : rien de ce qui suit ne s'exécute pour un inconnu. Elle doit venir **avant** tout ce qui affiche des données.

## La preuve

**Étape 1. Ouvrir la page protégée**
*Où* : terminal, puis navigateur à l'adresse `http://127.0.0.1:18501`.  

```bash
uv run streamlit run 02_interface_protegee.py --server.address 127.0.0.1 --server.port 18501
```

![page réservée](../img/04-proteger-une-interface/07-reservee.png)
*Écran : page réservée.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Se connecter » | envoie vers Keycloak |

*Résultat* : le champ de question a disparu.

**Étape 2. Essayer un mauvais mot de passe**
*Où* : page de connexion de Keycloak, après un clic sur « Se connecter ».  
Écrire `camille` et un mot de passe faux.

![connexion refusée](../img/04-proteger-une-interface/08-refus.png)
*Écran : connexion refusée.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Invalid username or password. » | même message si c'est le nom qui est faux, pour ne pas révéler les comptes existants |

*Résultat* : l'accès est refusé.

**Étape 3. Entrer avec le bon mot de passe**
*Où* : même page.  
Écrire le mot de passe de Camille, puis poser la question.

![page ouverte à Camille](../img/04-proteger-une-interface/09-connectee.png)
*Écran : page ouverte à Camille.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Connecté : Camille Martin » | nom transmis par Keycloak |
| 2 | « Se déconnecter » | ferme la session de Streamlit et celle de Keycloak |
| 3 | réponse | l'agent répond |

*Résultat* : Camille a sa réponse. Après une déconnexion, Keycloak redemande le mot de passe.

## Ce que ce chapitre ne protège pas encore

Arrêter la page avec Ctrl+C. Noah pourrait y entrer aussi. La page demande « avoir un compte », pas « avoir le droit ». Le chapitre 05 ajoute le contrôle du rôle, au bon endroit : dans l'API.

---

*Version décrite : Keycloak 26.8.4, essais du 24 décembre 2026. Détails et preuves : [rapport d'essais](../annexes/A6-rapport-d-essais.md).*
