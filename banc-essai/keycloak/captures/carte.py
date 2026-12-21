"""Carte de l'interface : ouvre chaque page de la console et relève ses onglets, boutons et champs.

Usage : uv run python banc-essai/keycloak/captures/carte.py   → img/carte/*.png et resultats/keycloak/captures/carte/*.txt
"""
from commun_keycloak import RACINE, URL, Admin, Keycloak
from playwright.sync_api import sync_playwright

IMAGES = RACINE / "documentations/img/carte"
TEXTES = RACINE / "banc-essai/resultats/keycloak/captures/carte"
D = "atelier-velo"
a = Admin()
camille, interface = a.compte("camille")["id"], a.client("interface-atelier")["id"]
portee, role = a.portee("api-assistant")["id"], a.get(f"{D}/roles/utilisateur-assistant").json()["id"]
PAGES = {
    "accueil": f"{URL}/admin/master/console/", "domaines": f"{URL}/admin/master/console/#/master/realms",
    **{n: f"{URL}/admin/master/console/#/{D}/{c}" for n, c in {
        "clients": "clients", "client": f"clients/{interface}/settings", "portees": "client-scopes",
        "portee": f"client-scopes/{portee}/settings", "roles": "roles", "role": f"roles/{role}/details", "comptes": "users",
        "compte": f"users/{camille}/settings", "groupes": "groups", "sessions": "sessions", "evenements": "events",
        "reglages-du-domaine": "realm-settings/general", "authentification": "authentication",
        "fournisseurs-d-identite": "identity-providers", "annuaires": "user-federation", "processus": "workflows"}.items()}}

IMAGES.mkdir(parents=True, exist_ok=True)
TEXTES.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    s = Keycloak(p, "carte")
    s.connexion()
    s.pg.set_viewport_size({"width": 1700, "height": 1000})
    for nom, adresse in PAGES.items():
        s.pg.goto(adresse)
        s.pg.reload()
        s.pg.wait_for_timeout(2500)
        s.pg.screenshot(path=IMAGES / f"{nom}.png")
        lire = lambda sel: list(dict.fromkeys(x.strip().replace("\n", " ") for x in s.pg.locator(sel).all_inner_texts() if x.strip()))
        zone = "main "
        lignes = {"onglets": lire(zone + "[role=tab]"), "boutons": lire(zone + "button:not([role=tab])")[:25],
                  "champs": lire(zone + "label")[:40]}
        (TEXTES / f"{nom}.txt").write_text(f"{adresse}\n" + "\n".join(f"{k} : {' | '.join(v)}" for k, v in lignes.items()) + "\n")
        print(nom, lignes["onglets"], lignes["boutons"][:12], flush=True)
    s.pg.goto(f"{URL}/realms/{D}/account/")
    s.fermer()
