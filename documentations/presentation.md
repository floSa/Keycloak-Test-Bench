# Keycloak en une page

Une page Streamlit ou une API d'agent ne demande rien à la personne qui l'ouvre. Sur un réseau, tout le monde peut donc s'en servir, y compris des outils que l'agent peut actionner.

Keycloak tient les comptes à part. Une personne s'y connecte une fois ; il remet à l'application un **jeton**, un texte signé valable cinq minutes. Chaque application lit le jeton et décide.

## Ce que le dépôt montre

| Morceau | Sans protection | Avec Keycloak |
|---|---|---|
| page Streamlit | ouverte à tous | connexion exigée, 7 lignes |
| API de l'agent | répond au premier venu | 401 sans jeton, 403 sans le bon rôle |
| programme de nuit | emprunterait un compte humain | a sa propre identité |
| serveur d'outils MCP | tout agent peut modifier le stock | lecture et modification séparées, selon la personne |

## À retenir

- La protection est dans l'API et dans les outils, pas dans la page, et jamais dans la consigne donnée au modèle.
- Un jeton doit nommer son destinataire. Keycloak ne l'écrit pas tout seul.
- Un compte désactivé garde l'accès jusqu'à la fin de son jeton.
- Keycloak demande de l'entretien. Pour une seule page, un portail plus léger suffit.

## Pour qui

Pour plusieurs applications qui partagent des comptes et des droits. Le [chapitre 10](manuel/10-choix-d-architecture.md) aide à décider ; le [manuel](README.md) commence au chapitre 01.
