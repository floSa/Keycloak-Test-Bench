"""Points avancés par les chapitres 06, 08, 10 et 11 : secret régénéré, portée non permise, HTTP sur un autre nom,
API pendant un arrêt de Keycloak, compte d'administration perdu, « Full scope allowed ».

Usage : uv run python banc-essai/keycloak/essai_complements.py   (arrête puis redémarre l'instance du manuel)
"""
import os
import pty
import secrets
import subprocess
import time

import httpx
from commun import API, DOMAINE, OIDC, RACINE, URL, Admin, Journal, contenu, jeton, programme, questionner
from instance import PROVISOIRE, attendre, instance
from playwright.sync_api import sync_playwright

j = Journal("essai-complements")
a = Admin()


def compose(*args, **env):
    return subprocess.run(["service/compose.sh", *args], cwd=RACINE, capture_output=True, text=True, env={**os.environ, **env})


j("\n## 1. Secret régénéré (client créé pour l'essai)")
a.post(f"{DOMAINE}/clients", json={"clientId": "essai-secret", "publicClient": False, "serviceAccountsEnabled": True})
ident = a.client("essai-secret")["id"]


def obtenir(secret, **plus):
    return httpx.post(f"{OIDC}/token", data={"grant_type": "client_credentials", **plus}, auth=("essai-secret", secret))


ancien = a.secret("essai-secret")
nouveau = a.post(f"{DOMAINE}/clients/{ident}/client-secret").json()["value"]
j(f"ancien secret : {obtenir(ancien).status_code} ; nouveau : {obtenir(nouveau).status_code}")
j.verifier("l'ancien secret ne marche plus", (obtenir(ancien).status_code, obtenir(nouveau).status_code) == (401, 200))
r = obtenir(nouveau, scope="outils:lire")
j(f"portée non permise au client : {r.status_code} {r.json()}")
j.verifier("portée non permise : invalid_scope", r.json().get("error") == "invalid_scope")
a.delete(f"{DOMAINE}/clients/{ident}")

j("\n## 2. API pendant un arrêt de Keycloak")
porteur = jeton("camille", secret=a.secret("interface-atelier"))["access_token"]
servir = ["uvicorn", "04_api_protegee:app", "--port=18502", "--log-level=error"]
with programme(servir, 18502):
    avant = questionner(porteur)
    compose("stop", "keycloak")
    pendant = questionner(porteur)
j(f"API déjà en marche : avant {avant}, pendant {pendant}")
with programme(servir, 18502):
    neuve = questionner(porteur)
j(f"API relancée pendant l'arrêt : {neuve}")
j.verifier("une API qui a déjà les clés continue, une API relancée répond 503", "200" in str(pendant) and "503" in str(neuve))

j("\n## 3. Mot de passe d'administration perdu")
secours = secrets.token_hex(12)
# même commande que le manuel, avec un vrai terminal : le mot de passe est demandé deux fois
maitre, esclave = pty.openpty()
p = subprocess.Popen(["service/compose.sh", "run", "--rm", "keycloak", "bootstrap-admin", "user", "--username", "secours"],
                     cwd=RACINE, stdin=esclave, stdout=esclave, stderr=esclave, close_fds=True)
os.close(esclave)
lu, reponses = "", 0
os.set_blocking(maitre, False)
t0 = time.time()
while time.time() - t0 < 120 and p.poll() is None:
    try:
        lu += os.read(maitre, 4096).decode(errors="ignore")
    except (BlockingIOError, OSError):
        pass
    if lu.lower().count("password") > reponses and lu.rstrip().endswith(":") and reponses < 2:
        os.write(maitre, f"{secours}\n".encode())
        reponses += 1
        time.sleep(1)
    time.sleep(0.2)
j(f"code {p.poll()}, mot de passe demandé {reponses} fois")
j("  " + " | ".join(x.strip()[:160] for x in lu.replace(secours, "***").splitlines() if "assword" in x or "ERROR" in x)[:500])
# changer la variable après coup ne change pas le compte
compose("up", "-d", KC_BOOTSTRAP_ADMIN_PASSWORD="autre-valeur")
attendre(URL)
s = Admin("secours", secours)
j(f"comptes d'administration : {[u['username'] for u in s.get('master/users').json()]}")
j.verifier("le compte de secours administre Keycloak", s.get(DOMAINE).status_code == 200)
j.verifier("une nouvelle valeur de KC_BOOTSTRAP_ADMIN_PASSWORD ne recrée pas installateur", not s.compte("installateur", "master"))
s.delete(f"master/users/{s.compte('secours', 'master')['id']}")
compose("up", "-d")
attendre(URL)

j("\n## 4. HTTP sans chiffrement, sous un autre nom que 127.0.0.1 (instance jetable)")
with instance("start-dev"), sync_playwright() as pw:
    nav = pw.chromium.launch(args=["--host-resolver-rules=MAP keycloak.atelier.example 127.0.0.1"])
    page = nav.new_page()
    envoye = []
    page.on("request", lambda r: envoye.append(r) if r.method == "POST" and "login-actions" in r.url else None)
    page.goto("http://keycloak.atelier.example:18481/realms/master/account/")
    page.locator("#username").fill("installateur")
    page.locator("#password").fill(PROVISOIRE)
    page.locator("#kc-login").click()
    page.wait_for_timeout(4000)
    ouvert = page.get_by_text("Personal info").count() > 0
    clair = PROVISOIRE in (envoye[0].post_data or "") and envoye[0].url.startswith("http://")
    j(f"connexion réussie : {ouvert} ; mot de passe envoyé en clair : {clair}")
    j.verifier("Keycloak accepte la connexion sans rien signaler, mot de passe lisible sur le réseau", ouvert and clair)
    nav.close()

j("\n## 5. « Full scope allowed » : tous les rôles de la personne dans chaque jeton")
a = Admin()
interface, secret = a.client("interface-atelier"), a.secret("interface-atelier")
portee, role = a.portee("api-assistant")["id"], a.get(f"{DOMAINE}/roles/utilisateur-assistant").json()
chemin = f"{DOMAINE}/client-scopes/{portee}/scope-mappings/realm"


def lire(nom):
    t = jeton(nom, secret=secret)["access_token"]
    return t, contenu(t).get("realm_access", {}).get("roles", []), contenu(t).get("aud")


j(f"réglage de départ : fullScopeAllowed={interface['fullScopeAllowed']}, rôles de Camille={lire('camille')[1]}")
large = "gestionnaire-stock" in lire("camille")[1]
j.verifier("l'interface reçoit aussi un rôle qui ne la concerne pas", interface["fullScopeAllowed"] and large)
try:
    a.put(f"{DOMAINE}/clients/{interface['id']}", json={**interface, "fullScopeAllowed": False})
    j(f"coupé, rien d'autre : rôles de Camille={lire('camille')[1]}")
    j.verifier("coupé, le jeton ne porte plus aucun rôle", not lire("camille")[1])
    a.post(chemin, json=[role])
    with programme(servir, 18502):
        camille, noah = lire("camille"), lire("noah")
        j(f"rôle ajouté à la portée : Camille rôles={camille[1]} → {questionner(camille[0])}")
        j(f"                          Noah rôles={noah[1]}, aud={noah[2]} → {questionner(noah[0])}")
        j.verifier("Camille entre avec le seul rôle utile ; Noah reste refusé",
                   camille[1] == ["utilisateur-assistant"] and questionner(camille[0])[0] == 200 and questionner(noah[0])[0] in (401, 403))
finally:
    a = Admin()
    a.request("DELETE", chemin, json=[role])
    a.put(f"{DOMAINE}/clients/{interface['id']}", json=interface)

j("\n## 6. Jeton volé présenté à l'API de compte de Keycloak")
vole = jeton("camille", secret=secret)["access_token"]
r = httpx.get(f"{URL}/realms/{DOMAINE}/account/", headers={"Authorization": f"Bearer {vole}", "Accept": "application/json"})
lu = r.json() if r.status_code == 200 else {}
j(f"lecture du profil : HTTP {r.status_code}, champs {sorted(lu)}")
r = httpx.post(f"{URL}/realms/{DOMAINE}/account/", json={**lu, "lastName": "Volée"},
               headers={"Authorization": f"Bearer {vole}", "Accept": "application/json"})
nouveau = Admin().compte("camille")["lastName"]
j(f"modification du nom : HTTP {r.status_code}, nom en base = {nouveau}")
c = Admin().compte("camille")
Admin().put(f"{DOMAINE}/users/{c['id']}", json={**c, "lastName": "Martin"})
j.verifier("un jeton destiné à l'API de l'atelier ouvre aussi le compte Keycloak de la personne", nouveau == "Volée")
j.fin()
