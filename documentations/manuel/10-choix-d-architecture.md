# 10. Choix d'architecture

> Ce chapitre apprend à décider si Keycloak convient à un projet, et à le justifier devant une équipe.
> **Point de départ** : les chapitres 04 à 09 lus ou pratiqués.
> **Durée** : environ 15 minutes de lecture. **Avant** : chapitre 09.

<!-- sans-capture : chapitre de décision, aucune action à l'écran -->

## Les trois questions qui décident

1. **Qui doit savoir qui appelle ?** Si la réponse est « personne, il suffit que l'équipe entre », un portail devant la page suffit. Si une API ou un outil doit connaître la personne et ses droits, il faut des jetons.
2. **Où sont déjà les comptes ?** Si l'entreprise a Entra ID, Okta ou Google Workspace, un second annuaire est une charge et un risque.
3. **Qui s'en occupera dans un an ?** Un fournisseur d'identité se met à jour, se sauvegarde et se surveille. Sans personne pour le faire, mieux vaut un service géré ou un outil plus petit.

## Ce qui fait choisir Keycloak

- Plusieurs applications, écrites avec des outils différents, doivent partager les mêmes comptes.
- Il y a des programmes sans utilisateur et des serveurs d'outils MCP, pas seulement des pages.
- Les droits varient selon les personnes.
- Les données d'identité doivent rester chez soi.
- Il faut SAML (l'ancienne règle de connexion des logiciels d'entreprise), un annuaire LDAP (la liste centrale des employés) ou des connexions par d'autres fournisseurs, sans version payante.
- Une personne peut consacrer du temps aux mises à jour.

## Ce qui ferait changer d'avis

| Si… | Alors plutôt… |
|---|---|
| une seule page, une petite équipe | oauth2-proxy avec les comptes existants, ou Authelia |
| moins de 1 Go de mémoire disponible | Authelia : moins de 30 Mo selon l'éditeur ; ni SAML, ni connexion par d'autres fournisseurs |
| l'entreprise a déjà un fournisseur d'identité | ce fournisseur, directement ; ou Keycloak **entre** lui et les applications, si elles sont nombreuses |
| personne pour suivre les mises à jour | un service géré |
| un serveur d'outils MCP ouvert à des agents inconnus | attendre que `resource` et CIMD sortent de l'expérimental, ou choisir un fournisseur qui les prend en charge |
| portail et fournisseur dans un seul outil | authentik ; une partie de ses fonctions est payante |

Tarifs, mémoire et fonctions de ces outils viennent de leurs éditeurs ; ils n'ont pas été installés ici. Sources dans l'[annexe A1](../annexes/A1-evaluation.md#sources).

## Les décisions prises dans ce dépôt

| Décision | Raison | Ce qu'on perd |
|---|---|---|
| un domaine pour toute l'application, `master` réservé à l'administration | un droit d'administration ne se mélange pas aux comptes des utilisateurs | deux endroits à régler |
| contrôle du rôle dans l'API, pas dans la page | la page peut être contournée, pas l'API | un appel réseau de plus |
| jeton vérifié sur place, sans question à Keycloak | 0,7 ms au lieu de 7 ms ; l'API supporte un arrêt très court de Keycloak, 5 minutes au plus | un compte désactivé garde l'accès jusqu'à 5 minutes |
| un destinataire par API et par serveur d'outils | un jeton volé dans une application ne sert pas dans les autres ; il ouvre quand même le compte Keycloak de la personne | une portée à créer à chaque fois |
| rôles du domaine, pas rôles par application | un seul endroit à lire, moins d'erreurs | moins de finesse si les applications se multiplient |
| une portée par action dangereuse, en plus du rôle | le client d'un agent peut n'avoir que la lecture, même si la personne peut écrire ; à régler client par client | deux réglages à tenir |
| PostgreSQL et mode production dès le premier jour | pas de passage délicat plus tard | un conteneur de plus |

## Où placer le contrôle dans une application à agents

```text
personne ──> page ──> API de l'agent ──> agent ──> serveur d'outils ──> données
               1            2                              3
```

1. **La page** : connexion, confort d'utilisation. Ce n'est pas une protection suffisante.
2. **L'API** : identité et rôle. C'est la porte principale.
3. **Le serveur d'outils** : droit sur chaque action. C'est la dernière porte. Si l'agent est trompé par un texte piégé, elle limite les dégâts aux droits accordés, sans les empêcher : une action grave demande en plus une confirmation humaine.

Le modèle n'est jamais une porte. Lui écrire « ne modifie pas le stock » est une consigne, pas une interdiction : seul le refus du serveur d'outils en est une.

Une règle de la spécification MCP mérite d'être connue : un serveur d'outils **ne doit pas transmettre** à un autre service le jeton qu'il a reçu. S'il appelle une autre API, il lui faut un jeton destiné à cette API. Ce cas n'est pas traité dans les exemples.

## Combien cela coûte

| Poste | Ordre de grandeur |
|---|---|
| licence | 0 |
| mémoire | 1 à 2 Go |
| lignes dans une page Streamlit | 6, et un fichier de réglages |
| lignes dans une API | environ 25, une fois pour toutes |
| réglages dans la console, par API | une portée, son destinataire, son rôle |
| entretien | lire les notes de version, mettre à jour, tester une restauration |

Le coût réel est l'entretien. Keycloak a publié 14 avis de sécurité de gravité haute et 1 critique en 24 mois (relevé de l'annexe A1). Les outils plus petits en publient aussi : 5 critiques pour oauth2-proxy sur la même période. Installer sans suivre les mises à jour serait pire que ne rien installer.

## La décision en une phrase

**Plusieurs applications, des rôles, des programmes ou des outils, et quelqu'un pour l'entretenir : Keycloak. Une page et une équipe : un portail. Un fournisseur déjà en place : le garder.**

---

*Version décrite : Keycloak 26.8.4, essais du 24 décembre 2026. Détails et preuves : [rapport d'essais](../annexes/A6-rapport-d-essais.md).*
