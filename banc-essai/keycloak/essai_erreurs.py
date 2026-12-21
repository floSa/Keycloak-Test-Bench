"""Chapitre 08 : les erreurs qui coûtent cher, chacune provoquée puis corrigée.

Usage : uv run python banc-essai/keycloak/essai_erreurs.py
Les réglages et comptes ajoutés pour l'essai sont retirés à la fin.
"""
import importlib.util
import subprocess
import sys
import time

import httpx
import jwt
from commun import COMPTES, DOMAINE, EXEMPLES, OIDC, URL, Admin, Journal, contenu, jeton, ouvrir_session
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from instance import IMAGE, PROVISOIRE, URL_ESSAI, docker, instance, lancer, supprimer

j = Journal("essai-erreurs")
sys.path.insert(0, str(EXEMPLES))
spec = importlib.util.spec_from_file_location("api_protegee", EXEMPLES / "04_api_protegee.py")
api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(api)


def stricte(t):
    """L'API du chapitre 05, telle quelle."""
    try:
        return "ACCEPTÉ", api.exiger("utilisateur-assistant")(api.verifier(HTTPAuthorizationCredentials(scheme="Bearer", credentials=t)))
    except HTTPException as e:
        return f"refusé {e.status_code} ({e.detail})", None


def negligente(t, **options):
    """La même vérification, avec une option coupée."""
    try:
        jwt.decode(t, api.CLES.get_signing_key_from_jwt(t), algorithms=["RS256"], issuer=api.EMETTEUR,
                   audience="api-assistant", options=options)
        return "ACCEPTÉ"
    except jwt.PyJWTError as e:
        return f"refusé ({e})"


a = Admin()
d = DOMAINE
secret = a.secret("interface-atelier")
interface = a.client("interface-atelier")

j("\n## 1. Jeton expiré")
a.put(f"{d}/clients/{interface['id']}", json={**interface, "attributes": {**interface["attributes"], "access.token.lifespan": "2"}})
court = jeton("camille", secret=secret)["access_token"]
a.put(f"{d}/clients/{interface['id']}", json={**interface, "attributes": {**interface["attributes"], "access.token.lifespan": ""}})
j(f"tout de suite : {stricte(court)[0]}")
time.sleep(4)
j(f"4 secondes après : {stricte(court)[0]}")
j(f"API qui ne regarde pas la date : {negligente(court, verify_exp=False)}")
j.verifier("jeton expiré refusé par l'API, accepté par l'API négligente",
           "expired" in stricte(court)[0] and negligente(court, verify_exp=False) == "ACCEPTÉ")

j("\n## 2. Destinataire non vérifié")
a.post(f"{d}/clients", json={"clientId": "forum-velo", "publicClient": True, "redirectUris": ["http://127.0.0.1:18599/*"]})
forum = a.client("forum-velo")
try:
    autre = jeton("camille", client="forum-velo", retour="http://127.0.0.1:18599/retour")["access_token"]
    j(f"jeton obtenu par le forum : azp={contenu(autre)['azp']}, aud={contenu(autre)['aud']}")
    j(f"API du chapitre 05 : {stricte(autre)[0]}")
    j(f"API qui ne regarde pas le destinataire : {negligente(autre, verify_aud=False)}")
    j.verifier("le jeton d'une autre application est refusé, sauf par l'API négligente",
               "401" in stricte(autre)[0] and negligente(autre, verify_aud=False) == "ACCEPTÉ")

    j("\n## 3. Adresse de retour")
    adresse = f"{OIDC}/auth?response_type=code&scope=openid&client_id={{}}&redirect_uri={{}}"
    r = httpx.get(adresse.format("interface-atelier", "http://127.0.0.1:18599/vol"))
    j(f"adresse non déclarée : HTTP {r.status_code}, « Invalid parameter: redirect_uri » affiché : {'Invalid parameter: redirect_uri' in r.text}")
    j.verifier("adresse inconnue refusée avant même la connexion", r.status_code == 400)
    r = httpx.get(adresse.format("interface-atelier", "http://localhost:18501/oauth2callback"))
    j(f"localhost au lieu de 127.0.0.1 : HTTP {r.status_code}")
    j.verifier("la comparaison est exacte", r.status_code == 400)
    a.put(f"{d}/clients/{forum['id']}", json={**forum, "redirectUris": ["*"]})
    r = ouvrir_session(adresse.format("forum-velo", "https://pirate.example/vol"), "camille")
    j(f"avec « * » comme adresse autorisée, le code part vers : {r.headers['location'].split('?')[0]}")
    j.verifier("le joker envoie le code de Camille à un site étranger", r.headers["location"].startswith("https://pirate.example/vol?"))

    j("\n## 4. Rôle lu au mauvais endroit")
    a.post(f"{d}/clients/{forum['id']}/roles", json={"name": "utilisateur-assistant"})
    role = a.get(f"{d}/clients/{forum['id']}/roles/utilisateur-assistant").json()
    a.post(f"{d}/users/{a.compte('noah')['id']}/role-mappings/clients/{forum['id']}", json=[role])
    n = contenu(jeton("noah", secret=secret)["access_token"])
    j(f"jeton de Noah : realm_access={n['realm_access']['roles']}")
    j(f"                resource_access={n['resource_access']}")
    au_sommet = contenu(jeton("camille", secret=secret)["access_token"]).get("roles", [])
    partout = n["realm_access"]["roles"] + [r for x in n["resource_access"].values() for r in x["roles"]]
    j(f"lire jeton['roles'] : {au_sommet} chez Camille, qui serait refusée")
    j(f"rassembler tous les rôles : Noah {'ACCEPTÉ' if 'utilisateur-assistant' in partout else 'refusé'}, avec un rôle du forum")
    j(f"lire realm_access.roles : Noah {'ACCEPTÉ' if 'utilisateur-assistant' in n['realm_access']['roles'] else 'refusé'}")
    j.verifier("seule la lecture au bon endroit refuse Noah sans refuser Camille", not au_sommet and
               "utilisateur-assistant" in partout and "utilisateur-assistant" not in n["realm_access"]["roles"])
finally:
    a.delete(f"{d}/clients/{forum['id']}")

j("\n## 5. Compte désactivé, jeton encore valable")
camille = a.compte("camille")
porteur = jeton("camille", secret=secret)["access_token"]
a.post(f"{d}/clients", json={"clientId": "api-assistant", "publicClient": False, "standardFlowEnabled": False})
try:
    def demander_a_keycloak():
        return httpx.post(f"{OIDC}/token/introspect", data={"token": porteur},
                          auth=("api-assistant", a.secret("api-assistant"))).json()["active"]
    avant = demander_a_keycloak()
    a.put(f"{d}/users/{camille['id']}", json={**camille, "enabled": False})
    apres = demander_a_keycloak()
    j(f"compte désactivé ; API du chapitre 05 : {stricte(porteur)[0]}")
    j(f"question posée à Keycloak (introspection) : actif avant={avant}, après={apres}")
    j.verifier("le jeton reste accepté sur signature seule, plus par introspection", stricte(porteur)[0] == "ACCEPTÉ" and avant and not apres)
finally:
    a.put(f"{d}/users/{camille['id']}", json={**camille, "enabled": True})
    a.delete(f"{d}/clients/{a.client('api-assistant')['id']}")

j("\n## 6. Compte administrateur facile")


def ouvre(nom, mdp):
    r = httpx.post(f"{URL_ESSAI}/realms/master/protocol/openid-connect/token",
                   data={"grant_type": "password", "client_id": "admin-cli", "username": nom, "password": mdp})
    return r.status_code


with instance("start-dev", nom="admin", mot_de_passe="admin"):
    t0 = time.time()
    essais = 0
    for mdp in ("123456", "password", "keycloak", "admin"):
        essais += 1
        if ouvre("admin", mdp) == 200:
            break
    comptes = Admin("admin", mdp, URL_ESSAI).get("master/users").json()
    j(f"admin/admin trouvé en {essais} essais et {time.time() - t0:.1f} s ; comptes lisibles : {[u['username'] for u in comptes]}")
    j.verifier("le mot de passe d'exemple ouvre tout", bool(comptes))
    ad = Admin("admin", "admin", URL_ESSAI)
    ad.post("", json={"realm": "neuf", "enabled": True, "users": [{"username": "x", "enabled": True, "credentials": [
        {"type": "password", "value": "bon"}]}]})
    ad = Admin("admin", "admin", URL_ESSAI)
    protege = ad.get("neuf").json()["bruteForceProtected"]
    essayer = lambda mdp: httpx.post(f"{URL_ESSAI}/realms/neuf/protocol/openid-connect/token", data={
        "grant_type": "password", "client_id": "admin-cli", "username": "x", "password": mdp}).json().get("error_description", "ouvert")
    def cinquante():
        t = time.time()
        for i in range(50):
            essayer(f"faux{i}")
        return time.time() - t
    ad.put(f"neuf/users/{ad.compte('x', 'neuf')['id']}", json={**ad.compte("x", "neuf"), "email": "x@neuf.example", "firstName": "X", "lastName": "Y"})
    duree = cinquante()
    sans = essayer("bon")
    ad.put("neuf", json={"bruteForceProtected": True})
    cinquante()
    avec = essayer("bon")
    j(f"domaine neuf : protection contre les essais répétés = {protege}")
    j(f"50 mauvais mots de passe en {duree:.1f} s, puis le bon : {sans} ; protection activée : {avec}")
    j.verifier("rien ne freine les essais par défaut ; le réglage bloque", not protege and sans == "ouvert" and avec != "ouvert")

j("\n## 7. Mode développement")
pirate = {"Host": "pirate.example"}
fiche = "/realms/master/.well-known/openid-configuration"
with instance("start-dev"):
    e = httpx.get(URL_ESSAI + fiche, headers=pirate).json()
    j(f"start-dev, requête avec l'en-tête Host: pirate.example → issuer = {e['issuer']}")
    a2 = Admin("installateur", url=URL_ESSAI, mot_de_passe=PROVISOIRE)
    a2.post("", json={"realm": "travail", "enabled": True})
    a2 = Admin("installateur", url=URL_ESSAI, mot_de_passe=PROVISOIRE)
    avant = [r["realm"] for r in a2.get("").json()]
    supprimer()
    lancer("start-dev")
    a2 = Admin("installateur", url=URL_ESSAI, mot_de_passe=PROVISOIRE)
    apres = [r["realm"] for r in a2.get("").json()]
    j(f"domaines avant de recréer le conteneur : {avant} ; après : {apres}")
s = httpx.get(URL + fiche, headers=pirate).json()
j(f"instance du manuel (start, adresse fixée), même requête → issuer = {s['issuer']}")
j.verifier("le mode développement laisse le visiteur choisir l'adresse écrite dans les jetons", "pirate" in e["issuer"] and "pirate" not in s["issuer"])
j.verifier("sans base externe, tout disparaît avec le conteneur", "travail" in avant and "travail" not in apres)
supprimer()
docker("run", "-d", "--name", "banc-kc-essai", "--memory", "2g", IMAGE, "start")
code = docker("wait", "banc-kc-essai")
journal = subprocess.run(["docker", "logs", "banc-kc-essai"], capture_output=True, text=True)
derniere = (journal.stdout + journal.stderr).strip().splitlines()[-1]
j(f"« start » sans aucun réglage s'arrête (code {code}) : {derniere}")
j.verifier("le mode production refuse de démarrer sans chiffrement déclaré", "HTTPS" in derniere)
supprimer()
j.fin()
