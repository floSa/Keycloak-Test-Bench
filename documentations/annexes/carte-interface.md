# Carte de l'interface

Liste de contrôle de la couverture du manuel : chaque page, menu, onglet, fenêtre et réglage visible de l'interface de Keycloak 26.8.4, avec le chapitre de la partie 1 qui l'explique. Relevé le 24 décembre 2026 par Playwright, une fois connecté (scripts de `banc-essai/keycloak/captures/`, texte et inventaire de chaque page dans `banc-essai/resultats/keycloak/captures/carte/`). Une capture de repérage par page est gardée dans `../img/carte/`.

## Pages

| Page ou menu | Chemin d'accès | Éléments (boutons, onglets, réglages) | Manuel qui le couvre |
|---|---|---|---|
| Page d'accueil | domaine `master` | onglets Welcome, Server info, Provider info | 03 ; 09 (Server info). Non couvert : Provider info, liste technique |
| Manage realms | menu | Create realm, recherche | 03 |
| Clients | menu, onglet Clients list | Create client, recherche, Import client | 04, 06, 07. Non couvert : Import client, hors du besoin |
| Clients, autres onglets | menu Clients | Initial access token, Client registration | 07 (inscription automatique, à laisser fermée) |
| Fiche d'un client | Clients › nom | Settings, Credentials, Client scopes, Service account roles | 04, 05, 06, 07 |
| Fiche d'un client, autres onglets | Clients › nom | Keys, Roles, Sessions, Advanced, Events | 08 (Roles). Non couvert : Keys et Advanced, réglages d'experts ; Sessions et Events, vus au niveau du domaine en 09 |
| Client scopes | menu | Create client scope, recherche | 05, 07 |
| Fiche d'une portée | Client scopes › nom | Settings, Mappers, Scope | 05, 07 |
| Realm roles | menu | Create role | 03, 07 |
| Fiche d'un rôle | Realm roles › nom | Details, Associated roles, Attributes, Users in role, Admin events | 03 (Details). Non couvert : rôles composés et attributs, hors du besoin |
| Users | menu | Add user, Delete user, recherche | 03 |
| Fiche d'un compte | Users › nom | Details, Credentials, Role mapping, interrupteur Enabled | 03, 08 |
| Fiche d'un compte, autres onglets | Users › nom | Groups, Consents, Identity provider links, Sessions, Events, Workflows | 09 (Sessions, Events au niveau du domaine). Non couvert : le reste, hors du besoin |
| Groups | menu | Create group | Non couvert : un rôle par personne suffit à deux comptes |
| Sessions | menu | liste, Action | 09 |
| Events | menu | User events, Admin events | 09. Non couvert : Admin events, même principe |
| Realm settings, Events | Realm settings | User events settings | 09 |
| Realm settings, Security defenses | Realm settings | Brute force detection, Headers | 08. Non couvert : Headers, valeurs de départ gardées |
| Realm settings, autres onglets | Realm settings | General, Login, Email, Themes, Keys, Localization, Sessions, Tokens, Client policies, User profile, User registration | Non couvert : valeurs de départ gardées ; Client policies essayé par programme (annexe A5) |
| Authentication | menu | Flows, Required actions, Policies | Non couvert : double vérification non essayée (annexe A6) |
| Identity providers | menu | liste des fournisseurs | Non couvert : demande un compte en ligne |
| User federation | menu | LDAP, Kerberos | Non couvert : demande un annuaire |
| Workflows | menu | Create workflow | Non couvert : hors du besoin |
| Page de connexion | adresse d'une application | nom, mot de passe, messages de refus | 03, 04, 08 |
| Page personnelle | `/realms/atelier-velo/account/` | Personal info, Account security, Applications | 03 |
