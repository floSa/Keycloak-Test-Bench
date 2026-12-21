# Journal

Une entrée par étape, la plus récente en bas. Sert à reprendre après une interruption : la dernière entrée dit où en est le travail et quelle est la prochaine étape.

## Décisions en attente

| N° | Décision | Option prudente retenue | Date |
|---|---|---|---|

## Entrées

### 24 décembre 2026 — Initialisation

- Fait : dépôt créé à partir du squelette (arborescence, outils de `banc-essai/communs/`, `banc.env`).
- Résultat : `verifier_docs.py` signale les pages encore à écrire.
- Suite : phase A (diagnostic de la machine), puis phase C (cadrage).

### 24 décembre 2026 — Installation, exemples, essais

- Fait : Keycloak 26.8.4 en mode production avec PostgreSQL ; application d'exemple ouverte puis protégée ; captures des chapitres 03 à 09.
- Résultat : cinq essais conformes, mesures enregistrées dans `banc-essai/resultats/keycloak/`.
- Défauts trouvés par les essais et corrigés : sauvegarde saine déclarée illisible, clients créés sans secret.

### 24 décembre 2026 — Rédaction

- Fait : 12 chapitres, 6 annexes, carte de l'interface.
- Suite : relecture par un lecteur neuf, corrections, arrêt de la pile (volume gardé).

### 24 décembre 2026 — Relecture et rejeu

- Fait : 28 remarques d'un lecteur neuf traitées ; parcours complet rejoué à la souris sur une installation neuve, dans un clone.
- Trouvé en rejouant : commande du chapitre 07 qui échouait (en-têtes MCP absents), réglage « Full scope allowed » à couper (erreur 8 du chapitre 08).

### 24 décembre 2026 — Contrôle des faits et HTTPS

- Fait : 23 remarques d'un second relecteur traitées ; essai HTTPS derrière Caddy ; durée de survie de l'API pendant un arrêt mesurée.
- Corrigé : `restaurer.sh` pouvait effacer la base sans copie valable ; une archive plus récente que Keycloak est refusée.
- Suite possible : double vérification, certificat public, autre fournisseur d'identité, échange de jetons entre services.

### 24 décembre 2026 — Clôture

- État : 12 chapitres, 6 annexes, 78 vérifications conformes sur 78, `verifier_docs.py` à 0 point. Pile arrêtée, volume `banc-kc-postgres-donnees` gardé.
- Manque : double vérification, certificat public et vrai nom de domaine, annuaire LDAP ou autre fournisseur, forte charge, client MCP du commerce, vrai modèle de langage, échange de jetons entre services.
- À revoir à la prochaine version de Keycloak : fonctions MCP expérimentales, « Full scope allowed ».
- Première commande pour reprendre : `service/demarrer.sh`, puis `uv run python service/configurer.py --verifier` (attendu : 0 élément manquant).
