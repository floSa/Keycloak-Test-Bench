# Keycloak : service, banc d'essai et manuel utilisateur

**Keycloak tient les comptes, vérifie les mots de passe et dit aux applications qui se présente et avec quels droits.** Ce dépôt l'installe sur sa propre machine, protège avec lui une application IA complète et montre ce qui se passe quand un réglage manque.

Commencer par le **[manuel utilisateur](documentations/README.md)**. Le cœur du manuel est « protéger une application IA » : [une page Streamlit](documentations/manuel/04-proteger-une-interface.md), [une API FastAPI](documentations/manuel/05-proteger-une-api.md), [un programme sans utilisateur](documentations/manuel/06-programme-sans-utilisateur.md) et [un serveur d'outils MCP](documentations/manuel/07-proteger-des-outils-mcp.md).

![Docker](https://img.shields.io/badge/docker-compose-2496ED)
![Keycloak](https://img.shields.io/badge/keycloak-26.8.4-informational)
![Python](https://img.shields.io/badge/python-uv-informational)
![Licence](https://img.shields.io/badge/licence-MIT-green)

```text
Keycloak-Test-Bench/
├── service/            installer, démarrer, arrêter, sauvegarder, restaurer, configurer
├── banc-essai/
│   ├── exemples/       l'application, ouverte puis protégée
│   ├── keycloak/       essais, mesures et captures d'écran
│   ├── communs/        outils partagés
│   └── resultats/      résultats bruts
└── documentations/
    ├── manuel/         12 chapitres
    ├── annexes/        mesures, matériel, automatisation, exploitation, essais
    └── img/            captures annotées
```

Les données, les mots de passe et les sauvegardes restent dans `donnees/`, ignoré par git. L'agent d'exemple utilise un **faux modèle** : aucun modèle de langage n'est nécessaire.

## Lancer Keycloak

Il faut Docker et [uv](https://docs.astral.sh/uv/).

```bash
service/installer.sh
```

Ouvrir ensuite `http://127.0.0.1:18480/admin/`. L'adresse n'est accessible que depuis la machine. Arrêt et redémarrage : `service/arreter.sh`, `service/demarrer.sh`.

Pour créer d'un coup le domaine, les comptes et les applications du manuel, **sans** suivre les chapitres 03 à 07 :

```bash
uv run python service/configurer.py
```

## Rejouer les essais

```bash
uv run python banc-essai/keycloak/essai_protection.py
```

Les autres essais sont décrits dans [banc-essai](banc-essai/README.md).

## Résultats

| Mesure | Valeur |
|---|---|
| Vérifications conformes | 78 sur 78, en sept essais |
| Temps ajouté par demande, jeton vérifié par l'API | 0,7 ms |
| Temps ajouté par demande, question posée à Keycloak | 7 ms |
| Mémoire de Keycloak | 0,5 Go au repos, 0,9 Go après une charge |
| Mise à jour 26.7.5 vers 26.8.4 | 29 secondes ; comptes, secrets et clés conservés |
| Restauration sur une machine vide | 30 secondes |
| Autorisation MCP du 28 juillet 2026 | suffisante pour des clients déclarés ; deux points encore expérimentaux |

Détail : [annexe A1](documentations/annexes/A1-evaluation.md). Décider : [choix d'architecture](documentations/manuel/10-choix-d-architecture.md). Bilan : [rapport](documentations/rapport.md). Versions et licences : [fiche technique](documentations/fiche-technique.md).
