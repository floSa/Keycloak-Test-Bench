# 11. En cas de problème

> Ce chapitre apprend à trouver une cause à partir d'un message.
> **Point de départ** : un message d'erreur, dans le navigateur, l'API ou le terminal.
> **Durée** : à consulter au besoin. **Avant** : le chapitre où l'erreur est apparue.

<!-- sans-capture : les écrans d'erreur sont montrés aux chapitres 04, 05 et 08 -->

## Ce qu'il faut savoir

Deux réflexes répondent à la plupart des questions :

- **lire le jeton** : ses champs disent presque toujours pourquoi il est refusé ;
- **lire le journal de Keycloak** : `service/compose.sh logs --tail 50 keycloak`.

Pour voir ce que contiendrait le jeton d'une personne, sans rien installer : console, menu « Clients », `interface-atelier`, onglet « Client scopes », puis « Evaluate ». Choisir la personne dans « Users », puis cliquer à droite sur « Generated access token ». Ne pas coller un vrai jeton dans un site en ligne : pendant sa durée de vie, il ouvre l'accès.

## Connexion

| Message ou signe | Cause probable | Remède |
|---|---|---|
| « Invalid parameter: redirect_uri » | l'adresse de retour demandée n'est pas celle du client | copier l'adresse exacte dans « Valid redirect URIs » ; `localhost` et `127.0.0.1` sont différents |
| « Invalid username or password. » avec le bon mot de passe | mauvais domaine, ou compte bloqué après trop d'essais | lire le nom du domaine au-dessus du formulaire ; attendre, ou débloquer dans « Users » |
| Keycloak demande un nouveau mot de passe | « Temporary » laissé sur « On » | en choisir un, ou refaire l'étape sans « Temporary » |
| Streamlit : erreur sur `st.user` ou `st.login` | fichier `secrets.toml` absent, ou page lancée d'un autre dossier | lancer depuis `banc-essai/exemples` |
| la page entre sous le mauvais compte | Keycloak se souvient de la personne précédente | se déconnecter, ou ouvrir une fenêtre privée |

## Jeton refusé

| Réponse | Cause probable | Remède |
|---|---|---|
| 401, « Audience doesn't match » ou « missing the "aud" claim » | aucun destinataire écrit par Keycloak ; ou personne sans le rôle, si la portée est réservée à un rôle (chapitre 08, erreur 8) | chapitre 05, « Écrire le destinataire dans le jeton » ; ou « Users », onglet « Role mapping » |
| 401, « Signature has expired » | jeton de plus de 5 minutes | se reconnecter ; un programme demande un nouveau jeton |
| 401, « Invalid issuer » | l'adresse de Keycloak diffère entre le jeton et l'API | la même adresse partout, à la lettre près |
| 401 toujours, après un réglage dans Keycloak | l'ancien jeton est encore utilisé | se déconnecter puis se reconnecter |
| 403, rôle exigé | la personne n'a pas le rôle | « Users », onglet « Role mapping », puis nouvelle connexion |
| 503, « Keycloak injoignable » | l'API ne peut pas lire les clés publiques | `service/etat.sh` |
| `invalid_scope` | portée demandée, mais pas permise au client | client, onglet « Client scopes » |

## Serveur d'outils MCP

| Signe | Cause probable | Remède |
|---|---|---|
| 403, « insufficient_scope », alors que la portée existe | « Include in token scope » est coupé | fiche de la portée, onglet « Settings » |
| « A new access token was rejected or has already expired » | la personne n'a pas le rôle, donc pas la portée, donc pas le destinataire | chapitre 07, « La preuve » |
| le navigateur ne s'ouvre pas | normal avec `BROWSER=true` ; sinon, pas de navigateur relié au terminal | copier l'adresse affichée par le programme |

## Service

| Signe | Cause probable | Remède |
|---|---|---|
| port 18501, 18502, 18503 ou 18504 déjà utilisé | un exemple précédent tourne encore | l'arrêter avec Ctrl+C dans son terminal |
| le conteneur s'arrête aussitôt : « Key material not provided to setup HTTPS » | mode `start` sans certificat et sans `KC_HTTP_ENABLED` | comparer avec `service/compose.yml` |
| un élément manque dans une liste de la console | dix lignes par page | utiliser la recherche |
| la console affiche l'ancien domaine | adresse changée à la main | recharger la page |
| mot de passe d'administration perdu | — | créer un compte de secours, ci-dessous |

## Mot de passe d'administration perdu

Changer `KC_BOOTSTRAP_ADMIN_PASSWORD` ne sert à rien : cette valeur n'est lue qu'à la création de la base. Il faut arrêter Keycloak et créer un compte de secours.

**Étape 1. Créer le compte de secours**
*Où* : terminal, dossier `Keycloak-Test-Bench`.  
Arrêter Keycloak. La seconde commande demande un mot de passe, puis sa confirmation.

```bash
service/compose.sh stop keycloak
```

```bash
service/compose.sh run --rm keycloak bootstrap-admin user --username secours
```

*Résultat* : le compte provisoire `secours` existe.

**Étape 2. Redémarrer et réparer**
*Où* : terminal, puis console.  

```bash
service/demarrer.sh
```

Entrer avec `secours`, donner un nouveau mot de passe à `gerante`, puis supprimer `secours`.

*Résultat* : `gerante` peut de nouveau administrer Keycloak.

## Tout recommencer

Cette commande **efface** les comptes, les réglages et les mots de passe de ce dépôt. Elle demande une confirmation. Les sauvegardes restent.

```bash
banc-essai/communs/nettoyer.sh
```

---

*Version décrite : Keycloak 26.8.4, essais du 24 décembre 2026. Détails et preuves : [rapport d'essais](../annexes/A6-rapport-d-essais.md).*
