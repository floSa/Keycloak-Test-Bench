# A6. Rapport d'essais

> **Objet** : méthode, résultats, pièges, points non essayés.
> **Prérequis** : aucun.
> **Version décrite** : Keycloak 26.8.4, PostgreSQL 18.7, essais du 24 décembre 2026
> **Statut des informations** : [Vérifié] essai exécuté dans ce dépôt ; [Source] documentation citée ; [Estimation] calcul ou jugement ; [À tester] non essayé
> **Précautions** : les essais créent puis retirent des comptes dans l'instance du manuel ; ne pas les lancer sur une instance réelle.

## Sommaire

- [Méthode](#méthode)
- [Résultats](#résultats)
- [Constats inattendus](#constats-inattendus)
- [Défauts trouvés et corrigés](#défauts-trouvés-et-corrigés)
- [Non testé](#non-testé)
- [Dépannage](#dépannage)
- [Sources](#sources)

## Méthode

Chaque geste du manuel dans la console a été fait à la souris par un programme (Playwright), qui prend les captures. Chaque refus a été provoqué par un compte ou un jeton sans droit. Les essais destructeurs tournent sur une instance à part, supprimée ensuite. Aucun modèle de langage n'est utilisé : l'agent est un faux modèle.

## Résultats

| Essai | Vérifications conformes | Résultat brut |
|---|---|---|
| accès permis et refusés | 16 sur 16 | [essai-protection](../../banc-essai/resultats/keycloak/essai-protection-2026-12-24.txt) |
| autorisation MCP | 11 sur 11 | [essai-mcp](../../banc-essai/resultats/keycloak/essai-mcp-2026-12-24.txt) |
| erreurs coûteuses | 12 sur 12 | [essai-erreurs](../../banc-essai/resultats/keycloak/essai-erreurs-2026-12-24.txt) |
| exploitation, depuis un clone neuf | 22 sur 22 | [essai-exploitation](../../banc-essai/resultats/keycloak/essai-exploitation-2026-12-24.txt) |
| compléments | 10 sur 10 | [essai-complements](../../banc-essai/resultats/keycloak/essai-complements-2026-12-24.txt) |
| HTTPS derrière Caddy | 6 sur 6 | [essai-https](../../banc-essai/resultats/keycloak/essai-https-2026-12-24.txt) |
| arrêt de Keycloak | 1 sur 1 | [essai-arret](../../banc-essai/resultats/keycloak/essai-arret-2026-12-24.txt) |
| mesures | | [banc](../../banc-essai/resultats/keycloak/banc-2026-12-24-defaut.json) |

## Constats inattendus

1. Le jeton de Keycloak ne nomme pas l'API : une API stricte refuse d'abord tout le monde.
2. Une portée sans rôle exigé est donnée à qui la demande.
3. Un défaut de droit peut donner 401 et non 403 : sans la portée, il n'y a pas non plus de destinataire.
4. Le kit MCP Python 2.4.1 ne contrôle pas le destinataire par défaut.
5. Rien ne freine les essais de mots de passe dans un domaine neuf ; une fois activé, le seuil de départ est de 30 échecs.
6. Une ancienne version démarre sur une base déjà mise à niveau, avec un simple avertissement.
7. En mode développement, Keycloak accepte une connexion en HTTP sous un autre nom que `127.0.0.1`, mot de passe en clair ; essai fait depuis la machine.
8. Par défaut, chaque jeton porte tous les rôles de la personne (« Full scope allowed ») ; l'éditeur a déclaré ce réglage obsolète.
9. Le parcours du manuel, rejoué sur une installation neuve, s'est arrêté une fois sur une page de console qui ne se chargeait pas (« Failed to fetch dynamically imported module »). Le rejeu suivant est allé au bout. Cause non trouvée ; le lien « Reload » de la page est fait pour ce cas.
10. Une API qui vérifie les jetons sur place s'arrête quand même 5 minutes après un arrêt de Keycloak : elle veut relire les clés publiques.
11. Un jeton destiné à une API ouvre aussi l'API de compte de Keycloak : l'essai a modifié le nom de Camille avec lui.

## Défauts trouvés et corrigés

| Défaut du dépôt | Trouvé par | Correction |
|---|---|---|
| `sauvegarder.sh` déclarait illisible une copie saine | essai d'exploitation | contrôle réécrit |
| `configurer.py` créait des clients sans secret sur une installation neuve | essai d'exploitation | type de client déclaré |
| `restaurer.sh` pouvait effacer la base alors que sa mise de côté avait échoué | relecture du code | arrêt avant tout effacement, copie contrôlée |
| l'archive portait la version écrite dans un réglage, pas celle de la base | relecture du code | version lue dans la base |

## Non testé

- Certificat public et vrai nom de domaine ; plusieurs instances de Keycloak.
- Double vérification, connexion par Google ou un annuaire LDAP, SAML.
- Envoi de courriels (mot de passe oublié).
- Montée en charge au-delà de huit demandeurs, et avec des milliers de comptes.
- Un client MCP du commerce : seul le client du kit Python a été essayé.
- Un vrai modèle de langage.
- L'échange d'un jeton contre un autre, quand un serveur d'outils appelle une autre API.
- Windows avec Docker Desktop.

## Dépannage

| Signe | Cause | Remède |
|---|---|---|
| un essai signale un écart après une interruption | client ou réglage d'essai resté en place | `uv run python service/configurer.py --verifier`, puis relancer |

## Sources

Les résultats bruts sont dans [`banc-essai/resultats/keycloak/`](../../banc-essai/resultats/keycloak/).
