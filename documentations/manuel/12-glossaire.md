# 12. Glossaire

> Ce chapitre apprend le sens des mots du manuel, par ordre alphabétique.
> **Point de départ** : un mot rencontré dans un chapitre.
> **Durée** : à consulter au besoin. **Avant** : rien.

| Mot | Sens | Chapitre |
|---|---|---|
| Adresse de retour (« redirect URI ») | adresse où Keycloak renvoie le navigateur après la connexion | 04 |
| API | adresse que des programmes appellent pour obtenir une réponse | 05 |
| CIMD | document qu'un client publie à une adresse, et qui le présente à un serveur d'autorisation | 07 |
| Client | application ou programme qui fait confiance à Keycloak | 04 |
| « Client credentials » | échange du secret d'un programme contre un jeton à son nom | 06 |
| Clé de signature | clé avec laquelle Keycloak signe les jetons ; sa moitié publique sert à les vérifier | 05 |
| Compte de service | compte que Keycloak crée derrière un programme | 06 |
| Conteneur | programme tout préparé que Docker lance à part du reste | 02 |
| Connexion unique | une seule connexion pour plusieurs applications | 01 |
| Cookie | petite donnée que le navigateur garde et renvoie à chaque visite | 04 |
| Destinataire (`aud`, « audience ») | application pour laquelle un jeton est fait | 05 |
| Domaine (« realm ») | ensemble fermé de comptes, de rôles et de clients | 03 |
| Émetteur (`iss`, « issuer ») | adresse du domaine qui a signé le jeton | 05 |
| Fournisseur d'identité | service qui tient les comptes et dit qui se présente | 01 |
| Introspection | question posée à Keycloak : ce jeton est-il encore valable ? | 08 |
| Jeton | texte signé qui dit qui se présente, pour quelle application et jusqu'à quand | 01 |
| JWT | format du jeton : trois morceaux séparés par des points | 05 |
| « Mapper » | réglage qui écrit une information dans le jeton | 05 |
| LDAP | façon commune d'interroger un annuaire, la liste centrale des employés | 10 |
| MCP | façon commune de donner des outils à un agent | 07 |
| Mode développement (`start-dev`) | démarrage sans réglage ni protection, pour essayer | 08 |
| OAuth 2.0 | règles publiques pour obtenir et présenter un jeton | 01 |
| OpenID Connect | OAuth 2.0, avec l'identité de la personne en plus | 01 |
| PKCE | code fabriqué à chaque connexion ; il protège un client sans secret | 07 |
| Portée (« scope ») | ce qu'une application demande le droit de faire | 05 |
| Proxy inverse | serveur placé devant une application ; il reçoit les visiteurs, chiffre et filtre | 09 |
| Rôle | droit donné à une personne ou à un programme | 01 |
| SAML | règle de connexion plus ancienne qu'OpenID Connect, encore demandée par des logiciels d'entreprise | 10 |
| Session | période pendant laquelle Keycloak se souvient d'une personne | 09 |

---

*Version décrite : Keycloak 26.8.4, essais du 24 décembre 2026. Détails et preuves : [rapport d'essais](../annexes/A6-rapport-d-essais.md).*
