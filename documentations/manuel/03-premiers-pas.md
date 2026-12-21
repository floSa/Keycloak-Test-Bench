# 03. Premiers pas

> Ce chapitre apprend à créer un compte d'administration, un domaine, un rôle et deux utilisateurs.
> **Point de départ** : Keycloak installé ; le fichier `donnees/IDENTIFIANTS-LOCAUX.txt` ouvert à côté.
> **Durée** : environ 15 minutes. **Avant** : chapitre 02.

## Ce qu'il faut savoir

Un **domaine** (« realm » à l'écran) est un ensemble fermé : ses comptes, ses rôles, ses applications. Deux domaines ne partagent rien.

Au départ, Keycloak contient un seul domaine, nommé `master`. Il sert à administrer Keycloak. Les applications vont dans un domaine à part, ici `atelier-velo`.

Un **rôle** est un droit qui porte un nom. Le chapitre crée `utilisateur-assistant`, « peut interroger l'assistant de l'atelier ». Camille le reçoit ; Noah, non. Cette différence sert à tous les essais des chapitres suivants.

## Remplacer le compte provisoire

L'installation a créé le compte `installateur`. Keycloak le considère comme provisoire et l'affiche dans un bandeau jaune. Il faut un vrai compte, puis supprimer celui-ci.

**Étape 1. Se connecter**
*Où* : navigateur, adresse `http://127.0.0.1:18480/admin/`.  
Écrire `installateur` et son mot de passe, puis cliquer sur « Sign In ».

![page de connexion de Keycloak](../img/03-premiers-pas/01-connexion.png)
*Écran : page de connexion de Keycloak.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Username or email » | nom du compte |
| 2 | « Password » | mot de passe |
| 3 | « Sign In » | ouvre la console d'administration |

*Résultat* : la console d'administration s'affiche.

**Étape 2. Se repérer**
*Où* : page d'accueil de la console.  
Repérer le domaine affiché en haut à gauche : tout ce qui est fait ensuite concerne ce domaine.

![accueil de la console d'administration](../img/03-premiers-pas/02-accueil.png)
*Écran : accueil de la console d'administration.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Keycloak », « Current realm » | domaine en cours ; « Keycloak » est le nom affiché du domaine `master` |
| 2 | « Manage realms » | liste des domaines, pour en créer un ou en changer |
| 3 | « Clients » | applications qui font confiance à Keycloak |
| 4 | « Users » | comptes |
| 5 | « Realm settings » | réglages du domaine |
| 6 | nom du compte | déconnexion, page personnelle |

*Résultat* : les menus utiles sont repérés.

**Étape 3. Créer le compte définitif**
*Où* : menu « Users », bouton « Add user ».  
Remplir le formulaire : `gerante`, `gerante@atelier-velo.example`, `Lucie`, `Gérante`. Cliquer sur « Create ».

![création du compte d'administration](../img/03-premiers-pas/03-compte-definitif.png)
*Écran : création du compte d'administration.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Username » | nom de connexion |
| 2 | « Create » | crée le compte |

*Résultat* : la fiche du compte s'ouvre.

**Étape 4. Donner un mot de passe**
*Où* : fiche de `gerante`, onglet « Credentials », bouton « Set password ».  
Écrire deux fois le mot de passe de `gerante` lu dans le fichier. Couper « Temporary », sinon Keycloak demandera d'en choisir un autre à la première connexion. Cliquer sur « Save », puis sur « Save password ».

![mot de passe du compte](../img/03-premiers-pas/04-mot-de-passe.png)
*Écran : mot de passe du compte.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Password » | mot de passe |
| 2 | « Password confirmation » | le même |
| 3 | « Temporary » | à couper (« Off ») pour un mot de passe définitif |
| 4 | « Save » | demande une confirmation, puis enregistre |

*Résultat* : le message « The password has been set successfully. » s'affiche.

**Étape 5. Donner le droit d'administrer**
*Où* : fiche de `gerante`, onglet « Role mapping », bouton « Assign role », choix « Realm roles ».  
Cocher « admin », puis cliquer sur « Assign ».

![attribution du rôle d'administration](../img/03-premiers-pas/05-role-admin.png)
*Écran : attribution du rôle d'administration.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « admin » | tous les droits sur tous les domaines ; à donner à très peu de personnes |
| 2 | « Assign » | attribue les rôles cochés |

*Résultat* : `gerante` peut administrer Keycloak.

**Étape 6. Supprimer le compte provisoire**
*Où* : menu « Users », après s'être déconnecté puis reconnecté en `gerante`.  
Pour se déconnecter : nom du compte en haut à droite, puis « Sign out ». Une fois reconnecté, cocher « installateur », cliquer sur « Delete user », puis confirmer.

![suppression du compte provisoire](../img/03-premiers-pas/06-supprimer-provisoire.png)
*Écran : suppression du compte provisoire.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | ligne « installateur » | compte à cocher |
| 2 | « Delete user » | supprime les comptes cochés |

*Résultat* : il ne reste que `gerante`, et le bandeau jaune a disparu.

## Créer le domaine

**Étape 1. Ouvrir la liste des domaines**
*Où* : menu « Manage realms ».  
Cliquer sur « Create realm ».

![liste des domaines](../img/03-premiers-pas/07-domaines.png)
*Écran : liste des domaines.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Manage realms » | ouvre cette liste |
| 2 | « Create realm » | ouvre le formulaire |

*Résultat* : la fenêtre « Create realm » s'affiche.

**Étape 2. Nommer le domaine**
*Où* : fenêtre « Create realm ».  
Écrire `atelier-velo`, puis cliquer sur « Create ». Ce nom fait partie de toutes les adresses : éviter les espaces, les accents et les changements.

![création du domaine](../img/03-premiers-pas/08-nouveau-domaine.png)
*Écran : création du domaine.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Realm name » | nom du domaine |
| 2 | « Create » | crée le domaine et s'y place |

*Résultat* : en haut à gauche, « atelier-velo » remplace « Keycloak ».

## Créer le rôle

**Étape 1. Créer le rôle**
*Où* : menu « Realm roles », bouton « Create role ».  
Vérifier d'abord le domaine affiché. Écrire `utilisateur-assistant`, puis « Peut interroger l'assistant de l'atelier » comme description, puis cliquer sur « Save ».

![création du rôle](../img/03-premiers-pas/09-nouveau-role.png)
*Écran : création du rôle.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « atelier-velo » | domaine en cours ; à vérifier avant toute création |
| 2 | « Realm roles » | rôles valables dans tout le domaine |
| 3 | « Role name » | nom lu par les applications, à la lettre près |
| 4 | « Description » | ce que le rôle permet |
| 5 | « Save » | crée le rôle |

*Résultat* : le rôle est créé ; personne ne l'a encore.

## Créer les deux utilisateurs

**Étape 1. Créer Camille**
*Où* : menu « Users », bouton « Create new user ».  
Remplir les quatre champs, puis cliquer sur « Create ».

![création du compte de Camille](../img/03-premiers-pas/10-nouveau-compte.png)
*Écran : création du compte de Camille.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Username » | `camille` |
| 2 | « Email » | `camille@atelier-velo.example`, adresse fictive |
| 3 | « First name » | `Camille` |
| 4 | « Last name » | `Martin` |
| 5 | « Create » | crée le compte |

*Résultat* : la fiche de Camille s'ouvre.

**Étape 2. Donner à Camille son mot de passe et son rôle**
*Où* : fiche de Camille.  
Refaire les gestes vus pour `gerante` : onglet « Credentials » pour le mot de passe du fichier, puis onglet « Role mapping » pour le rôle « utilisateur-assistant ».

![rôles de Camille](../img/03-premiers-pas/11-role-attribue.png)
*Écran : rôles de Camille.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Role mapping » | rôles du compte |
| 2 | « utilisateur-assistant » | rôle attribué |

*Résultat* : le rôle apparaît dans la liste.

**Étape 3. Créer Noah, sans rôle**
*Où* : menu « Users », bouton « Add user ».  
Créer `noah` (`noah@atelier-velo.example`, `Noah`, `Petit`) et lui donner son mot de passe. Ne lui attribuer **aucun** rôle.

*Résultat* : Noah existe, mais n'a pas le droit d'interroger l'assistant.

## Vérifier

**Étape 1. Se connecter en Camille**
*Où* : fenêtre de navigation privée, adresse `http://127.0.0.1:18480/realms/atelier-velo/account/`.  
La fenêtre privée évite de mélanger les connexions. Entrer avec `camille` et son mot de passe.

![page personnelle de Camille](../img/03-premiers-pas/12-espace-personnel.png)
*Écran : page personnelle de Camille.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Personal info » | nom et adresse, modifiables par Camille |
| 2 | « Account security » | mot de passe, double vérification, appareils connectés |

*Résultat* : Camille a sa page personnelle. Elle ne voit rien de l'administration.

---

*Version décrite : Keycloak 26.8.4, essais du 24 décembre 2026. Détails et preuves : [rapport d'essais](../annexes/A6-rapport-d-essais.md).*
