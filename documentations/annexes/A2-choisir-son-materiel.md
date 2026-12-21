# A2. Choisir son matériel

> **Objet** : mémoire, processeur et disque pour trois situations.
> **Prérequis** : aucun.
> **Version décrite** : Keycloak 26.8.4, PostgreSQL 18.7, essais du 24 décembre 2026
> **Statut des informations** : [Vérifié] essai exécuté dans ce dépôt ; [Source] documentation citée ; [Estimation] calcul ou jugement ; [À tester] non essayé
> **Précautions** : seule la première ligne du tableau a été essayée.

## Sommaire

- [Trois situations](#trois-situations)
- [Ce qui consomme](#ce-qui-consomme)
- [Dépannage](#dépannage)
- [Sources](#sources)

## Trois situations

| Situation | Mémoire | Processeur | Statut |
|---|---|---|---|
| essai sur un ordinateur, quelques comptes | 2 Go pour Keycloak, 512 Mo pour PostgreSQL | non limité dans l'essai (12 fils d'exécution) | [Vérifié] |
| petite équipe | 2 Go au moins | 2 cœurs | mémoire [Source], processeur [Estimation] |
| haute disponibilité | deux instances ou plus, base répliquée | selon les connexions | [À tester] |

Aucune carte graphique n'est utile. Le disque compte peu : la sauvegarde de l'essai pèse 92 Ko. [Vérifié] Les événements gardés sans limite font grossir la base. [Estimation]

## Ce qui consomme

- **Les connexions par mot de passe** : le calcul est volontairement lent, pour gêner les attaques. Compter 1 processeur pour 15 connexions par seconde. [Source]
- **Les sessions** gardées en mémoire. [Source]
- **La vérification des jetons ne coûte rien à Keycloak** quand l'API la fait sur place. [Vérifié]

## Dépannage

| Signe | Cause | Remède |
|---|---|---|
| Keycloak est arrêté par Docker, code 137 | limite de mémoire atteinte | augmenter `mem_limit` dans `service/compose.yml` |

## Sources

- [Dimensionnement, guide de Keycloak](https://www.keycloak.org/high-availability/multi-cluster/concepts-memory-and-cpu-sizing)
