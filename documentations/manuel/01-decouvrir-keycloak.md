# 01. Découvrir Keycloak

> Ce chapitre apprend à dire si une application a besoin de Keycloak, ou d'un outil plus simple.
> **Point de départ** : aucune installation ; il suffit de savoir ce qu'est une page Streamlit ou une API.
> **Durée** : environ 10 minutes de lecture. **Avant** : rien.

## Le problème

Un atelier de vélos a une page Streamlit : on y pose une question, un agent répond en lisant le stock. Sur l'ordinateur du développeur, tout va bien. Puis la page est ouverte sur le réseau pour que l'équipe s'en serve. Trois choses changent :

- **Toute personne qui connaît l'adresse entre.** Streamlit et FastAPI ne demandent rien tant que le programme ne le demande pas.
- **L'agent agit pour n'importe qui.** S'il sait modifier le stock, lire des documents internes ou appeler un modèle payant, un inconnu le peut aussi.
- **On ne sait pas qui a fait quoi.** Toutes les demandes se ressemblent.

Un mot de passe écrit dans le programme règle mal le problème : il est partagé par tous, il faut le changer partout quand une personne part, et chaque nouvelle application recommence.

## Ce que Keycloak apporte

Keycloak est un **fournisseur d'identité** : un service à part qui tient la liste des comptes, vérifie les mots de passe et dit aux applications qui se présente. Il est gratuit et son code est ouvert (licence Apache 2.0).

Une image : l'accueil d'un immeuble de bureaux. L'accueil contrôle la pièce d'identité une fois, puis remet un badge. Chaque porte lit le badge ; aucune ne redemande la pièce d'identité.

| Dans l'immeuble | Dans Keycloak |
|---|---|
| l'accueil | Keycloak |
| le badge, valable quelques minutes | le **jeton** : un texte signé qui dit qui se présente, pour quelle application et jusqu'à quand |
| les portes | les applications : page Streamlit, API, serveur d'outils pour agents |
| la mention « accès atelier » sur le badge | le **rôle** : un droit donné à une personne |

Ce que cela change :

- les applications ne voient jamais les mots de passe ;
- une seule connexion sert à plusieurs applications : c'est la **connexion unique** ;
- une personne qui part est désactivée à un seul endroit ;
- un programme peut avoir sa propre identité, distincte de celle des personnes.

Les règles suivies par Keycloak sont publiques. **OAuth 2.0** décrit comment obtenir un jeton ; **OpenID Connect**, bâti dessus, y ajoute l'identité de la personne. Streamlit, FastAPI et les serveurs MCP (des programmes qui donnent des outils à un agent, chapitre 07) savent les suivre, sans code propre à Keycloak.

## Ce que Keycloak ne fait pas

- Il ne protège rien tout seul : une application qui ne vérifie pas le jeton reste ouverte.
- Il ne chiffre pas le réseau : hors de l'ordinateur, il faut une adresse HTTPS.
- Il ne juge pas ce que répond l'agent : il dit qui a le droit de l'interroger.

## Quand Keycloak est de trop

Keycloak demande une base de données, environ 1 Go de mémoire et des mises à jour de sécurité fréquentes. Dans plusieurs cas, il y a plus simple :

| Situation | À prendre | Pourquoi |
|---|---|---|
| une page utilisée par une seule personne | rien : la garder sur `127.0.0.1`, l'adresse visible du seul ordinateur | ce qui n'est pas exposé n'a pas besoin de porte |
| quelques pages internes, comptes Google, Microsoft ou GitHub déjà en place | [oauth2-proxy](https://oauth2-proxy.github.io/oauth2-proxy/) | placé devant l'application, il renvoie vers ces comptes et ne laisse passer que les personnes connues ; il ne tient pas de comptes lui-même |
| quelques pages internes, peu de comptes, pas de fournisseur | [Authelia](https://www.authelia.com/) | un portail placé devant les applications ; comptes dans un fichier ou dans un annuaire (la liste centrale des employés) ; moins de 30 Mo de mémoire selon l'éditeur |
| une entreprise qui a déjà Entra ID, Okta ou Google Workspace | ce service | il remplit déjà le rôle de Keycloak ; le code des chapitres 04 et 05 change peu |
| plusieurs applications, des rôles, des programmes, des outils MCP, des données gardées chez soi | **Keycloak** | c'est son terrain |

Un portail placé devant une page suffit quand la règle est « l'équipe entre, les autres non ». Dès qu'une API doit savoir **qui** appelle et **ce que cette personne peut faire**, il faut des jetons, donc un fournisseur d'identité.

Le chapitre 10 reprend ce choix en détail, après la pratique.

## La suite

Les chapitres 02 et 03 installent Keycloak et créent les comptes. Les chapitres 04 à 07 protègent une application IA, morceau par morceau. Le chapitre 08 provoque les erreurs les plus coûteuses. Les chapitres 09 et 10 concernent l'exploitation et le choix.

L'agent utilisé partout est volontairement simple : **un faux modèle**. Une fonction choisit l'outil d'après les mots de la question. La protection ne dépend pas du modèle : elle serait la même avec un vrai.

---

*Version décrite : Keycloak 26.8.4, essais du 24 décembre 2026. Détails et preuves : [rapport d'essais](../annexes/A6-rapport-d-essais.md).*
