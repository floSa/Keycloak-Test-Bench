# 02. Installer Keycloak

> Ce chapitre apprend à installer, démarrer et arrêter Keycloak sur sa machine.
> **Point de départ** : un terminal ouvert dans le dossier `Keycloak-Test-Bench`, Docker démarré.
> **Durée** : environ 5 minutes. **Avant** : chapitre 01.

<!-- sans-capture : tout se passe dans le terminal ; la première page est montrée au chapitre 03 -->

## Ce qu'il faut savoir

Docker lance des programmes tout préparés, appelés **conteneurs**. L'installation en lance deux :

| Conteneur | Rôle |
|---|---|
| `banc-kc-keycloak` | Keycloak, à l'adresse `http://127.0.0.1:18480` |
| `banc-kc-postgres` | PostgreSQL, la base qui garde les comptes et les réglages |

`127.0.0.1` désigne l'ordinateur lui-même : rien n'est ouvert sur le réseau.

Il faut :

- le dossier `Keycloak-Test-Bench` copié sur la machine ;
- Docker, avec sa commande `docker compose` ;
- [uv](https://docs.astral.sh/uv/), qui lance les programmes Python des chapitres suivants ;
- `curl` et `openssl`, présents sur la plupart des systèmes Linux ;
- 3 Go de mémoire libre.

## Installer

**Étape 1. Lancer l'installation**
*Où* : terminal, dossier `Keycloak-Test-Bench`.  
Le script fabrique les mots de passe, démarre les deux conteneurs et attend la réponse de Keycloak. La première fois, Docker télécharge aussi les images.

```bash
service/installer.sh
```

*Résultat* : en moins d'une minute, hors téléchargement, les dernières lignes sont :

```text
Keycloak répond : http://127.0.0.1:18480
...
Keycloak est prêt : ouvrir http://127.0.0.1:18480/admin/ ; comptes dans donnees/IDENTIFIANTS-LOCAUX.txt
```

**Étape 2. Lire les mots de passe**
*Où* : terminal, même dossier.  
Le fichier contient le compte provisoire `installateur`, et les mots de passe des trois comptes fictifs à créer au chapitre 03.

```bash
cat donnees/IDENTIFIANTS-LOCAUX.txt
```

*Résultat* : quatre noms et quatre mots de passe s'affichent. Le dossier `donnees/` n'est jamais envoyé dans git.

**Étape 3. Installer les paquets Python**
*Où* : terminal, même dossier.  

```bash
uv sync
```

*Résultat* : les exemples des chapitres 04 à 07 sont prêts à tourner.

## Démarrer, arrêter, contrôler

| Besoin | Commande |
|---|---|
| voir l'état et la mémoire | `service/etat.sh` |
| arrêter, sans rien perdre | `service/arreter.sh` |
| redémarrer | `service/demarrer.sh` |
| lire les messages de Keycloak | `service/compose.sh logs --tail 50 keycloak` |

Après un redémarrage, Keycloak répond en 10 secondes environ.

## Aller plus vite, sans apprendre

**À ne pas lancer avant les chapitres 03 à 07** : ils créent les mêmes éléments à la souris, et les refus qu'ils montrent n'apparaîtraient plus. Pour réinstaller plus tard, une commande crée tout d'un coup : compte d'administration, domaine, rôles, comptes, applications, et les fichiers de secrets des exemples.

```bash
uv run python service/configurer.py
```

Elle sert aussi de contrôle : avec `--verifier`, elle ne crée rien et dit ce qui manque.

```bash
uv run python service/configurer.py --verifier
```

## Ce que l'installation a de particulier

- Keycloak tourne en **mode production** (`start`), avec une vraie base. Le mode développement (`start-dev`), celui de la plupart des tutoriels, a des dangers, montrés au chapitre 08.
- La connexion se fait en HTTP, sans chiffrement. C'est acceptable ici seulement parce que l'adresse ne sort pas de l'ordinateur. Sur un réseau, HTTPS est indispensable : chapitre 09.

---

*Version décrite : Keycloak 26.8.4, essais du 24 décembre 2026. Détails et preuves : [rapport d'essais](../annexes/A6-rapport-d-essais.md).*
