# 08. Les erreurs qui coûtent cher

> Ce chapitre apprend à reconnaître huit erreurs fréquentes, avec la preuve de ce que chacune laisse passer.
> **Point de départ** : l'application protégée des chapitres 04 à 07.
> **Durée** : environ 20 minutes. **Avant** : chapitre 07.

## Ce qu'il faut savoir

Ces erreurs ont un point commun : **tout semble marcher**. Camille entre, la démonstration est réussie. Le défaut ne se voit que du côté de la personne qui ne devrait pas entrer.

Un programme rejoue les sept premières erreurs et leurs corrections, dans un ordre un peu différent, puis retire ce qu'il a créé. Il dure 2 à 3 minutes et se lance depuis le dossier `Keycloak-Test-Bench` (`cd ../..` depuis les exemples) :

```bash
uv run python banc-essai/keycloak/essai_erreurs.py
```

## 1. Le destinataire du jeton n'est pas vérifié

C'est la plus grave, car la correction de facilité est tentante : au chapitre 05, couper le contrôle du destinataire, avec l'option `"verify_aud": False`, suffisait à faire entrer Camille.

L'essai déclare une seconde application, un forum de vélo. Camille s'y connecte. Le forum reçoit un jeton valable, signé par le même Keycloak, puis l'envoie à l'API :

| API | Jeton obtenu par le forum |
|---|---|
| chapitre 05, avec `audience="api-assistant"` | refusé 401, « Audience doesn't match » |
| la même, sans cette vérification | **accepté** |

Sans ce contrôle, chaque application du domaine peut agir partout au nom de ses visiteurs. Il suffit que la moins soignée soit piratée.

**À faire** : une portée « Audience » par API, et le destinataire exigé dans le code.

## 2. Un jeton expiré est accepté, ou l'expiration surprend

| API | Jeton de 2 secondes, présenté 4 secondes après |
|---|---|
| chapitre 05 | refusé 401, « Signature has expired » |
| la même, sans contrôle de la date | **accepté**, sans limite de temps |

L'autre moitié du problème touche les utilisateurs. Le jeton de Keycloak dure 5 minutes. Le cookie de Streamlit dure 30 jours, et Streamlit ne renouvelle pas le jeton. Après une pause, la page affiche donc encore « Connecté », mais l'API refuse.

**Étape 1. Relancer la page et l'API**
*Où* : deux terminaux, dossier `banc-essai/exemples`, puis navigateur à l'adresse `http://127.0.0.1:18501`.  
Une commande par terminal. Se connecter ensuite en Camille.

```bash
uv run uvicorn 04_api_protegee:app --port 18502
```

```bash
uv run streamlit run 05_interface_vers_api.py --server.address 127.0.0.1 --server.port 18501
```

*Résultat* : la page affiche « Connecté : Camille Martin ».

**Étape 2. Voir un jeton expiré**
*Où* : page Streamlit du chapitre 05, plus de 5 minutes après la connexion.  
Poser une question, lire le refus, puis cliquer sur « Se reconnecter ».

![jeton expiré, page encore ouverte](../img/08-erreurs-qui-coutent-cher/02-jeton-expire.png)
*Écran : jeton expiré, page encore ouverte.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Connecté : Camille Martin » | vient du cookie, pas de Keycloak |
| 2 | message de refus | l'API a répondu 401 |
| 3 | « Se reconnecter » | demande un nouveau jeton ; Keycloak se souvient de Camille et ne redemande pas le mot de passe |

*Résultat* : une nouvelle connexion, sans mot de passe, et la question peut être reposée.

**À faire** : garder des jetons courts et prévoir le bouton de reconnexion. Allonger le jeton à plusieurs heures cache le problème et aggrave l'erreur suivante.

## 3. Croire qu'un compte désactivé est coupé aussitôt

**Étape 1. Désactiver un compte**
*Où* : console, menu « Users », `camille`, interrupteur « Enabled » en haut.  
Se reconnecter d'abord en Camille sur la page, pour avoir un jeton neuf. Puis couper l'interrupteur et confirmer.

![compte de Camille désactivé](../img/08-erreurs-qui-coutent-cher/03-desactiver.png)
*Écran : compte de Camille désactivé.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Disabled » | aucune nouvelle connexion possible |

*Résultat* : le compte est désactivé.

**Étape 2. Reposer une question en Camille**
*Où* : page Streamlit restée ouverte, moins de 5 minutes après la connexion.  

![Camille désactivée, mais servie](../img/08-erreurs-qui-coutent-cher/04-toujours-connectee.png)
*Écran : Camille désactivée, mais servie.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Connecté : Camille Martin » | le cookie est toujours là |
| 2 | réponse | l'API accepte le jeton déjà émis |

*Résultat* : l'API répond encore, jusqu'à la fin du jeton : 5 minutes au plus. Réactiver ensuite le compte.

C'est le prix d'une vérification locale : l'API ne demande pas à Keycloak si la personne est toujours là. L'autre méthode, l'**introspection**, pose la question à chaque demande. Dans l'essai, elle voit le changement aussitôt, mais elle ajoute environ 7 ms par demande au lieu de 0,7 ms, et l'API ne peut plus rien vérifier quand Keycloak s'arrête.

**À faire** : jetons courts partout ; introspection seulement pour les actions graves, comme un paiement ou une suppression.

La page protégée du chapitre 04 est moins bien lotie : elle appelle l'agent directement et ne lit que son cookie. Une personne désactivée peut y rester jusqu'à 30 jours. Raison de plus pour placer le contrôle dans une API.

## 4. L'adresse de retour est fausse, ou trop large

**Étape 1. Provoquer le refus**
*Où* : fichier `.streamlit/secrets.toml`, ligne `redirect_uri`.  
Se déconnecter de la page. Écrire `localhost` à la place de `127.0.0.1`, relancer la page, cliquer sur « Se connecter ». Remettre ensuite la bonne valeur et relancer la page.
Pour Keycloak, `localhost` et `127.0.0.1` sont deux adresses différentes. La comparaison se fait à la lettre près : port, barre finale, `http` ou `https`.

![adresse de retour refusée](../img/08-erreurs-qui-coutent-cher/01-adresse-de-retour.png)
*Écran : adresse de retour refusée.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Invalid parameter: redirect_uri » | l'adresse demandée n'est pas dans la liste du client |

*Résultat* : Keycloak s'arrête avant même de demander le mot de passe.

Le remède de facilité est d'écrire `*` dans « Valid redirect URIs ». L'essai le fait, puis fabrique un lien dont l'adresse de retour est `https://pirate.example/vol`. Camille clique, voit la **vraie** page de Keycloak, donne son mot de passe, et Keycloak envoie son code de connexion au site pirate.

**À faire** : l'adresse exacte, une ligne par adresse réelle, jamais d'étoile. Elle se lit dans la barre du navigateur, après `redirect_uri=`.

## 5. Le rôle est lu au mauvais endroit

Un jeton Keycloak range les rôles à deux endroits :

| Endroit | Contenu |
|---|---|
| `realm_access.roles` | rôles du domaine, créés dans « Realm roles » |
| `resource_access.<client>.roles` | rôles propres à une application, créés dans l'onglet « Roles » d'un client |

L'essai crée dans le forum un rôle qui porte le même nom, `utilisateur-assistant`, et le donne à Noah. Trois façons de lire, trois résultats :

| Lecture dans l'API | Noah |
|---|---|
| `jeton["roles"]`, vu dans bien des exemples | refusé, mais Camille aussi : ce champ n'existe pas dans son jeton |
| tous les rôles rassemblés, sans regarder d'où ils viennent | **accepté**, grâce à un droit donné par le forum |
| `jeton["realm_access"]["roles"]` | refusé |

**À faire** : lire un seul endroit, choisi, et tester avec un compte **sans** le rôle.

## 6. Le compte administrateur facile

Beaucoup d'exemples démarrent Keycloak avec `admin` et `admin`. Sur une instance à part, un programme qui essaie quatre mots de passe courants trouve en une seconde environ. Il lit ensuite tous les comptes.

Autre surprise : dans un domaine neuf, **rien ne freine les essais**. Cinquante mauvais mots de passe passent en 2 secondes environ, et le bon est accepté juste après.

**Étape 1. Activer la protection**
*Où* : console, domaine `atelier-velo`, menu « Realm settings », onglet « Security defenses », puis « Brute force detection ».  
Choisir « Lockout temporarily », puis cliquer sur « Save ». À faire dans chaque domaine, **`master` compris**.

Ce réglage a un revers : un inconnu peut bloquer un compte en se trompant exprès. Un blocage temporaire vaut mieux qu'un blocage définitif, et la console d'administration ne doit pas être ouverte au public.

![protection contre les essais répétés](../img/08-erreurs-qui-coutent-cher/05-essais-repetes.png)
*Écran : protection contre les essais répétés.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Security defenses » | défenses du domaine |
| 2 | « Brute force detection » | protection contre les essais répétés |
| 3 | « Lockout temporarily » | bloque le compte un moment après trop d'échecs ; 30 échecs au départ, à baisser dans « Max login failures » |
| 4 | « Save » | enregistre |

*Résultat* : après 50 échecs, même le bon mot de passe est refusé, le temps de l'attente. Le message reste le même que pour un mot de passe faux.

**À faire** : mot de passe long et fabriqué au hasard, compte provisoire supprimé (chapitre 03), protection activée.

## 7. Le mode développement laissé en service

`start-dev` évite tous les réglages. C'est aussi son défaut :

| Essai | `start-dev` | `start`, réglé comme ici |
|---|---|---|
| visiteur qui prétend venir de `pirate.example` | la fiche du domaine annonce `http://pirate.example/...` comme émetteur | l'adresse reste celle qui a été fixée |
| conteneur supprimé puis recréé, sans volume (l'espace où Docker garde les données) | **domaines et comptes disparus** | tout est dans PostgreSQL |
| aucun certificat HTTPS | démarre sans rien dire | refuse de démarrer tant que le HTTP n'est pas demandé explicitement |

Le mode ne prévient pas non plus d'un danger simple. Ouvert en HTTP sous un autre nom que `127.0.0.1`, depuis la machine elle-même, Keycloak a accepté la connexion sans rien signaler ; le mot de passe est parti en clair. Au départ, il n'exige HTTPS que pour les visiteurs venus d'une adresse publique : un réseau d'entreprise n'est donc pas couvert.

La documentation de Keycloak dit d'éviter strictement ce mode en production ([guide des conteneurs](https://www.keycloak.org/server/containers)).

**À faire** : `start` dès le premier jour, comme dans ce dépôt. La différence tient en quelques lignes de `service/compose.yml`.

## 8. Chaque application reçoit tous les rôles

Au départ, Keycloak met dans **chaque** jeton **tous** les rôles de la personne. Le jeton de la page Streamlit contient ainsi `gestionnaire-stock`, qui ne sert qu'aux outils MCP. Si une application ne vérifie pas le destinataire (erreur 1), un seul jeton volé y donne tous les droits de Camille.

Même destiné à une API, un jeton ouvre aussi l'API de compte de Keycloak. Le programme `essai_complements.py` a pris un jeton de la page Streamlit et a changé avec lui le nom de famille de Camille. Raison de plus pour des jetons courts, jamais écrits dans un journal.

Le réglage s'appelle « Full scope allowed ». L'éditeur le dit risqué en production, l'a déclaré obsolète et va le supprimer ([guide de mise à jour](https://www.keycloak.org/docs/latest/upgrading/)). Il reste pourtant activé dans chaque nouveau client ; seul un avertissement dans le journal le rappelle.

**Étape 1. Couper le réglage**
*Où* : console, menu « Clients », `interface-atelier`, onglet « Client scopes », ligne « interface-atelier-dedicated », onglet « Scope ».  
Couper « Full scope allowed ».

![réglage des rôles d'une application](../img/08-erreurs-qui-coutent-cher/06-roles-du-jeton.png)
*Écran : réglage des rôles d'une application.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Scope » | rôles que l'application peut recevoir |
| 2 | « Full scope allowed » | coupé : l'application ne reçoit que les rôles ajoutés |

*Résultat* : le jeton ne contient plus aucun rôle. L'API refuserait même Camille : il faut l'étape suivante.

**Étape 2. Ajouter le rôle utile à la portée**
*Où* : menu « Client scopes », `api-assistant`, onglet « Scope », bouton « Assign role », choix « Realm roles ».  
Cocher `utilisateur-assistant`, puis cliquer sur « Assign ».

![rôle porté par la portée de l'API](../img/08-erreurs-qui-coutent-cher/07-role-de-la-portee.png)
*Écran : rôle porté par la portée de l'API.*

| N° | Élément | Rôle |
|---|---|---|
| 1 | « Scope » | rôles liés à la portée |
| 2 | « utilisateur-assistant » | seul rôle écrit dans les jetons destinés à l'API |

*Résultat* : après reconnexion, le jeton de Camille contient un seul rôle, et l'API répond. Noah reste refusé, mais avec le code 401 au lieu de 403 : sans le rôle, il n'obtient plus la portée, donc plus le destinataire.

**À faire** : ce réglage pour chaque application, avant la mise en service. Il est placé ici et non au chapitre 05 pour n'apprendre qu'une chose à la fois.

Les programmes d'essai du dépôt attendent le réglage de départ. Avant de les relancer : réactiver « Full scope allowed », et retirer le rôle de la portée `api-assistant` (case à cocher, puis « Unassign »).

Arrêter la page et l'API avec Ctrl+C, puis revenir au dossier du dépôt avec `cd ../..`.

## La liste à relire avant d'ouvrir une application

1. L'API vérifie signature, émetteur, **destinataire** et date.
2. Le rôle est lu à un seul endroit, et l'essai a été fait avec un compte qui ne l'a pas.
3. Chaque adresse de retour est exacte.
4. Chaque programme a son client et son secret, hors de git.
5. Les jetons durent quelques minutes.
6. Le compte provisoire est supprimé ; les essais répétés sont freinés, dans `master` aussi.
7. Keycloak tourne avec `start`, une vraie base et HTTPS.
8. « Full scope allowed » est coupé : chaque jeton ne porte que les rôles utiles.

---

*Version décrite : Keycloak 26.8.4, essais du 24 décembre 2026. Détails et preuves : [rapport d'essais](../annexes/A6-rapport-d-essais.md).*
