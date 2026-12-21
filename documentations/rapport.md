# Rapport de mission : Keycloak

Bilan du 24 décembre 2026.

## Ce qui est installé

| Composant | Version | Adresse |
|---|---|---|
| Keycloak | 26.8.4 | `http://127.0.0.1:18480` |
| PostgreSQL | 18.7 | réseau Docker du dépôt seulement |

Identifiants : `donnees/IDENTIFIANTS-LOCAUX.txt`, fichier local ignoré par git. Images et empreintes : [fiche technique](fiche-technique.md).

## Résultats en cinq lignes

1. Page, API, programme et serveur d'outils MCP protégés ; chaque accès sans droit est refusé (16 vérifications sur 16).
2. Vérifier le jeton dans l'API ajoute 0,7 ms ; interroger Keycloak à chaque demande en ajoute 7.
3. Sauvegarde, restauration sur machine vide et mise à jour réussies depuis un clone neuf (12 sur 12).
4. L'autorisation MCP du 28 juillet 2026 est couverte pour des clients déclarés ; `resource` et CIMD restent expérimentaux.
5. Les erreurs du chapitre 08 ont toutes été provoquées, puis corrigées (12 sur 12).

## Ce qui n'a pas été testé

HTTPS et serveur placé devant Keycloak, double vérification, annuaire, autre fournisseur, forte charge, client MCP du commerce, vrai modèle de langage. Liste complète : [annexe A6](annexes/A6-rapport-d-essais.md#non-testé).

## Contrôles

| Contrôle | Résultat |
|---|---|
| `verifier_docs.py` | 0 point |
| relecture par un lecteur neuf | 28 remarques, toutes traitées |
| secrets dans les fichiers suivis par git | aucun |
