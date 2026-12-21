"""Crée par l'API tout ce que les chapitres 03 à 07 créent à la souris. Ne modifie pas ce qui existe déjà.

Usage : uv run python service/configurer.py              crée ce qui manque, puis écrit les secrets des exemples
        uv run python service/configurer.py --verifier   ne crée rien ; code 1 s'il manque quelque chose
        --sans-secrets : ne pas écrire les fichiers de secrets des exemples (instances d'essai)
"""
import secrets
import sys

from admin import COMPTES, DOMAINE, RACINE, URL, Admin, lire_env

API, OUTILS = "api-assistant", "http://127.0.0.1:18503/mcp"
ROLES = {"utilisateur-assistant": "Peut interroger l'assistant de l'atelier", "gestionnaire-stock": "Peut modifier le stock"}
PERSONNES = {"camille": ("Camille", "Martin", ["utilisateur-assistant", "gestionnaire-stock"]), "noah": ("Noah", "Petit", [])}
# portée : (destinataire écrit dans le jeton, rôle exigé de la personne, visible dans « scope »)
PORTEES = {API: (API, None, False),
           "outils:lire": (OUTILS, "utilisateur-assistant", True),
           "outils:modifier": (OUTILS, "gestionnaire-stock", True)}
CLIENTS = {
    "interface-atelier": ({"redirectUris": ["http://127.0.0.1:18501/oauth2callback"]}, [API], []),
    "rapport-nocturne": ({"standardFlowEnabled": False, "serviceAccountsEnabled": True}, [API], []),
    "client-outils": ({"publicClient": True, "redirectUris": ["http://127.0.0.1:18504/callback"],
                       "attributes": {"pkce.code.challenge.method": "S256"}}, [], ["outils:lire", "outils:modifier"]),
}
manques = []


def manque(quoi, creer):
    """Signale un élément absent et le crée, sauf avec --verifier."""
    manques.append(quoi)
    print("absent :" if VERIFIER else "créé :", quoi)
    if not VERIFIER:
        creer()


def compte_definitif():
    """Remplace le compte provisoire par « gerante » (chapitre 03) quand la connexion de celle-ci échoue."""
    try:
        return Admin()
    except SystemExit:
        if VERIFIER:
            raise
    provisoire = Admin("installateur", lire_env(RACINE / "donnees/keycloak/.env")["KC_BOOTSTRAP_ADMIN_PASSWORD"])
    provisoire.post("master/users", json={
        "username": "gerante", "email": "gerante@atelier-velo.example", "firstName": "Lucie", "lastName": "Gérante",
        "enabled": True, "credentials": [{"type": "password", "value": COMPTES["GERANTE_MOT_DE_PASSE"], "temporary": False}]})
    role = provisoire.get("master/roles/admin").json()
    provisoire.post(f"master/users/{provisoire.compte('gerante', 'master')['id']}/role-mappings/realm", json=[role])
    a = Admin()
    a.delete(f"master/users/{a.compte('installateur', 'master')['id']}")
    print("créé : compte gerante ; compte provisoire installateur supprimé")
    return a


def main():
    a = compte_definitif()
    if DOMAINE not in [r["realm"] for r in a.get("").json()]:
        manque(f"domaine {DOMAINE}", lambda: a.post("", json={
            "realm": DOMAINE, "enabled": True, "bruteForceProtected": True}))
        if VERIFIER:
            return
        a = Admin()  # les droits sur un domaine neuf n'entrent que dans un nouveau jeton
    d = DOMAINE

    presents = [r["name"] for r in a.get(f"{d}/roles").json()]
    for nom, description in ROLES.items():
        if nom not in presents:
            manque(f"rôle {nom}", lambda: a.post(f"{d}/roles", json={"name": nom, "description": description}))

    def attribuer(chemin, qui, roles):
        deja = [r["name"] for r in a.get(chemin).json()]
        for role in roles:
            if role not in deja:
                manque(f"rôle {role} pour {qui}", lambda: a.post(chemin, json=[a.get(f"{d}/roles/{role}").json()]))

    for nom, (prenom, famille, roles) in PERSONNES.items():
        if not a.compte(nom):
            manque(f"compte {nom}", lambda: a.post(f"{d}/users", json={
                "username": nom, "email": f"{nom}@atelier-velo.example", "firstName": prenom, "lastName": famille,
                "enabled": True, "credentials": [{"type": "password", "value": COMPTES[f"{nom.upper()}_MOT_DE_PASSE"],
                                                  "temporary": False}]}))
        if a.compte(nom):
            attribuer(f"{d}/users/{a.compte(nom)['id']}/role-mappings/realm", nom, roles)

    for nom, (destinataire, role, visible) in PORTEES.items():
        if not a.portee(nom):
            manque(f"portée {nom}", lambda: a.post(f"{d}/client-scopes", json={
                "name": nom, "protocol": "openid-connect", "attributes": {"include.in.token.scope": str(visible).lower()},
                "protocolMappers": [{
                    "name": "destinataire", "protocol": "openid-connect", "protocolMapper": "oidc-audience-mapper",
                    "config": {"included.custom.audience": destinataire, "access.token.claim": "true",
                               "introspection.token.claim": "true"}}]}))
        portee = a.portee(nom)
        if portee:
            if destinataire not in [m["config"].get("included.custom.audience") for m in portee.get("protocolMappers", [])]:
                manques.append(nom)
                print(f"à corriger à la main : la portée {nom} n'écrit pas le destinataire {destinataire}")
            attribuer(f"{d}/client-scopes/{portee['id']}/scope-mappings/realm", f"la portée {nom}", [role] if role else [])

    for nom, (reglages, toujours, sur_demande) in CLIENTS.items():
        if not a.client(nom):
            manque(f"client {nom}", lambda: a.post(f"{d}/clients", json={
                "clientId": nom, "protocol": "openid-connect", "publicClient": False,  # sans cette précision, pas de secret
                "directAccessGrantsEnabled": False, **reglages}))
        c = a.client(nom)
        for genre, noms in (("default", toujours), ("optional", sur_demande)):
            for p in noms if c else []:
                chemin = f"{d}/clients/{c['id']}/{genre}-client-scopes"
                if p not in [x["name"] for x in a.get(chemin).json()]:
                    manque(f"portée {p} pour {nom}", lambda: a.put(f"{chemin}/{a.portee(p)['id']}"))
        if c and c.get("serviceAccountsEnabled"):
            service = a.get(f"{d}/clients/{c['id']}/service-account-user").json()
            attribuer(f"{d}/users/{service['id']}/role-mappings/realm", nom, ["utilisateur-assistant"])

    if not VERIFIER and "--sans-secrets" not in sys.argv:
        exemples = RACINE / "banc-essai/exemples"
        texte = (exemples / ".streamlit/secrets.toml.example").read_text()
        for valeur in (secrets.token_hex(32), a.secret("interface-atelier")):
            texte = texte.replace('"à-remplacer"', f'"{valeur}"', 1)
        for fichier, contenu in ((exemples / ".streamlit/secrets.toml", texte),
                                 (exemples / ".env", f"RAPPORT_SECRET={a.secret('rapport-nocturne')}\n")):
            fichier.touch(0o600)
            fichier.write_text(contenu)
    print(f"{len(manques)} élément(s) {'manquant(s)' if VERIFIER else 'créé(s)'} dans {URL}/realms/{d}")


if __name__ == "__main__":
    VERIFIER = "--verifier" in sys.argv
    main()
    sys.exit(1 if VERIFIER and manques else 0)
