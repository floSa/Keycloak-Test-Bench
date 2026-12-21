# A1. Évaluation : mesures et performances

> **Objet** : mesures brutes, comparaison avec les solutions voisines.
> **Prérequis** : chapitre 09.
> **Version décrite** : Keycloak 26.8.4, PostgreSQL 18.7, essais du 24 décembre 2026
> **Statut des informations** : [Vérifié] essai exécuté dans ce dépôt ; [Source] documentation citée ; [Estimation] calcul ou jugement ; [À tester] non essayé
> **Précautions** : mesures faites sur une seule machine partagée avec d'autres programmes, avec deux comptes ; elles donnent un ordre de grandeur, pas une capacité.

## Sommaire

- [Temps ajouté par demande](#temps-ajouté-par-demande)
- [Jetons et connexions](#jetons-et-connexions)
- [Mémoire et démarrage](#mémoire-et-démarrage)
- [Solutions voisines](#solutions-voisines)
- [Dépannage](#dépannage)
- [Sources](#sources)

Résultat brut : [`banc-2026-12-24-defaut.json`](../../banc-essai/resultats/keycloak/banc-2026-12-24-defaut.json). Programme : [`banc.py`](../../banc-essai/keycloak/banc.py).

## Temps ajouté par demande

500 demandes à la suite, une connexion déjà ouverte, faux modèle. [Vérifié]

| API | Médiane | 95 % des demandes sous | Ajout médian |
|---|---|---|---|
| ouverte | 0,88 ms | 1,43 ms | |
| jeton vérifié sur place (chapitre 05) | 1,62 ms | 3,28 ms | 0,74 ms |
| question à Keycloak à chaque demande (introspection) | 7,59 ms | 15,61 ms | 6,71 ms |

La toute première demande est plus lente : l'API télécharge les clés publiques de Keycloak. Elle est exclue de la mesure (20 demandes d'échauffement).

## Jetons et connexions

| Mesure | Médiane | 95 % sous |
|---|---|---|
| jeton d'un programme (300 essais) [Vérifié] | 8,8 ms | 15,5 ms |
| connexion complète d'une personne, trois échanges HTTP (50 essais) [Vérifié] | 82 ms | 134 ms |

Huit demandeurs simultanés ont obtenu 387 jetons par seconde. [Vérifié] Keycloak annonce de quoi dimensionner : 1 processeur pour 120 jetons de programme par seconde, et 1 pour 15 connexions par mot de passe par seconde. [Source : [dimensionnement](https://www.keycloak.org/high-availability/multi-cluster/concepts-memory-and-cpu-sizing)]

Un jeton de Camille pèse 1 459 octets ; il voyage à chaque demande. [Vérifié] Il grossit avec le nombre de rôles. [Estimation]

## Mémoire et démarrage

| Moment | Keycloak | PostgreSQL |
|---|---|---|
| 30 secondes après un redémarrage | 495 Mo | 64 Mo |
| après la charge de 2 000 jetons | 902 Mo | 78 Mo |

Limites fixées : 2 Go et 512 Mo. [Vérifié] L'éditeur compte 1 250 Mo de base par instance pour 10 000 sessions. [Source : même page]

Après la première installation, `service/etat.sh` affichait 1,26 Go ; cette valeur n'a pas été enregistrée dans un fichier.

Première installation : environ 45 secondes, images déjà présentes. Démarrage d'un conteneur existant : 9,8 secondes, arrêt non compté. [Vérifié]

## Solutions voisines

Aucune n'a été installée ici. [Source : pages des éditeurs ; DevBrain, comparatif « Fournisseurs d'identité » ; avis publiés sur GitHub, comptés le 24 décembre 2026]

| | Keycloak | authentik | Authelia | oauth2-proxy |
|---|---|---|---|---|
| Rôle | fournisseur d'identité complet | fournisseur et portail | portail, et fournisseur OpenID Connect | portail seul, devant un fournisseur existant |
| Protocoles donnés aux applications | OpenID Connect, SAML | OpenID Connect, SAML, LDAP, RADIUS | OpenID Connect | aucun : il transmet l'identité |
| Comptes | base, LDAP, autres fournisseurs | base, sources externes | fichier ou LDAP | ceux du fournisseur |
| Mémoire annoncée | 1 250 Mo | 2 Go au minimum pour l'ensemble | moins de 30 Mo | non relevée |
| Avis de sécurité, 24 mois : critiques, puis hauts | 1, 14 | 6, 26 | 0, 0 | 5, 2 |
| Version payante | non | oui, une partie des fonctions | non | non |
| Version relevée le 24 décembre 2026 | 26.8.4 | 2026.11.1 | 4.39.28 | 7.15.6 |

## Dépannage

| Signe | Cause | Remède |
|---|---|---|
| mesures dix fois plus lentes | machine chargée par d'autres programmes | `free -m`, attendre, relancer |
| `Client api-assistant already exists` | mesure interrompue avant son nettoyage | supprimer ce client dans la console |

## Sources

- Keycloak : [dimensionnement](https://www.keycloak.org/high-availability/multi-cluster/concepts-memory-and-cpu-sizing), [production](https://www.keycloak.org/server/configuration-production)
- Avis de sécurité : [Keycloak](https://github.com/keycloak/keycloak/security/advisories), [authentik](https://github.com/goauthentik/authentik/security/advisories), [Authelia](https://github.com/authelia/authelia/security/advisories), [oauth2-proxy](https://github.com/oauth2-proxy/oauth2-proxy/security/advisories)
- [oauth2-proxy](https://oauth2-proxy.github.io/oauth2-proxy/), [Authelia](https://www.authelia.com/), [authentik](https://docs.goauthentik.io/)
