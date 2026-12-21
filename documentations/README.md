# Keycloak : manuel utilisateur

Ce manuel apprend à installer Keycloak 26.8.4 et à protéger avec lui une application IA. Il s'adresse à un développeur Python qui n'a jamais mis en place de connexion centralisée. La partie 1 se lit dans l'ordre et suffit pour s'en servir ; la partie 2 donne les mesures et les preuves.

| Version décrite | Date des essais | Machine d'essai | Langue de l'interface |
|---|---|---|---|
| Keycloak 26.8.4, installé chez soi | 24 décembre 2026 | AMD Ryzen 5 9600X, 32 Go, WSL2 | anglais |

## Partie 1. Manuel utilisateur

| N° | Chapitre | Ce qu'on saura faire |
|---|---|---|
| 01 | [Découvrir Keycloak](manuel/01-decouvrir-keycloak.md) | dire si l'outil convient, ou s'il est de trop |
| 02 | [Installer Keycloak](manuel/02-installer-keycloak.md) | installer, démarrer, arrêter |
| 03 | [Premiers pas](manuel/03-premiers-pas.md) | créer un domaine, un rôle, des utilisateurs |
| | **Protéger une application IA** | |
| 04 | [Une interface Streamlit](manuel/04-proteger-une-interface.md) | exiger une connexion par le navigateur |
| 05 | [Une API](manuel/05-proteger-une-api.md) | vérifier un jeton et un rôle |
| 06 | [Un programme sans utilisateur](manuel/06-programme-sans-utilisateur.md) | donner sa propre identité à un programme |
| 07 | [Un serveur d'outils MCP](manuel/07-proteger-des-outils-mcp.md) | limiter ce qu'un agent peut faire au nom d'une personne |
| | **Tenir dans la durée** | |
| 08 | [Les erreurs qui coûtent cher](manuel/08-erreurs-qui-coutent-cher.md) | reconnaître huit défauts qui ne se voient pas |
| 09 | [Exploiter Keycloak](manuel/09-exploiter.md) | surveiller, sauvegarder, restaurer, mettre à jour |
| 10 | [Choix d'architecture](manuel/10-choix-d-architecture.md) | décider et justifier |
| 11 | [En cas de problème](manuel/11-en-cas-de-probleme.md) | réparer à partir d'un message |
| 12 | [Glossaire](manuel/12-glossaire.md) | retrouver le sens d'un mot |

## Partie 2. Évaluation et compléments

| N° | Annexe | Contenu |
|---|---|---|
| A1 | [Évaluation : mesures et performances](annexes/A1-evaluation.md) | temps, mémoire, solutions voisines |
| A2 | [Choisir son matériel](annexes/A2-choisir-son-materiel.md) | trois situations |
| A3 | [Automatiser](annexes/A3-automatiser.md) | adresses, programmes du dépôt |
| A4 | [Exploitation](annexes/A4-exploitation.md) | scripts, retour arrière, sécurité |
| A5 | [Fonctionnement interne](annexes/A5-fonctionnement-interne.md) | chemin d'une connexion, autorisation MCP point par point |
| A6 | [Rapport d'essais](annexes/A6-rapport-d-essais.md) | méthode, constats, ce qui n'a pas été testé |
| | [Carte de l'interface](annexes/carte-interface.md) | chaque écran et le chapitre qui le couvre |

## Parcours conseillés

| Objectif | Lire |
|---|---|
| Savoir si l'outil convient | 01, puis 10 |
| Protéger une page au plus vite | 02, 03, 04 |
| Protéger un agent et ses outils | 02 à 07 |
| Relire une application existante | 08 |
| Exploiter et dépanner | 09, 11, A4 |

## Ce qui reste ouvert

| Point | Raison | Où c'est suivi |
|---|---|---|
| Certificat public et vrai nom de domaine | HTTPS essayé avec Caddy, sur `localhost` seulement | [A6](annexes/A6-rapport-d-essais.md#non-testé) |
| Double vérification, annuaire, connexion par un autre fournisseur | hors du besoin décrit, ou compte en ligne nécessaire | A6 |
| Fonctions MCP expérimentales de Keycloak | essayées ; à revoir quand elles seront stables | [A5](annexes/A5-fonctionnement-interne.md#autorisation-mcp-point-par-point) |
