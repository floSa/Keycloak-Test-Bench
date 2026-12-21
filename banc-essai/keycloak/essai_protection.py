"""Chapitres 04 à 07 : chaque accès sans droit est refusé, chaque accès permis fonctionne.

Usage : uv run python banc-essai/keycloak/essai_protection.py
"""
import httpx
from commun import API, EXEMPLES, OUTILS, Admin, DOMAINE, Journal, client_outils, contenu, jeton, lire_env, programme, questionner

j = Journal("essai-protection")
admin = Admin()
secret = admin.secret("interface-atelier")

j("\n## API ouverte")
with programme(["uvicorn", "03_api_ouverte:app", "--port=18502"], 18502):
    code, corps = questionner()
    j(f"sans jeton : {code} {corps}")
    j.verifier("le premier venu obtient une réponse", code == 200)

j("\n## API protégée")
with programme(["uvicorn", "04_api_protegee:app", "--port=18502"], 18502):
    camille, noah = (jeton(n, secret=secret)["access_token"] for n in ("camille", "noah"))
    c = contenu(camille)
    j("jeton de Camille : " + str({k: c[k] for k in ("iss", "aud", "azp", "preferred_username", "realm_access", "scope")}
                                  | {"durée": c["exp"] - c["iat"]}))
    for quoi, porteur, attendu in (("sans jeton", None, 401), ("texte quelconque", "abc", 401),
                                   ("jeton modifié", camille[:-6] + "AAAAAA", 401),
                                   ("Noah, sans le rôle", noah, 403), ("Camille, avec le rôle", camille, 200)):
        code, corps = questionner(porteur)
        j(f"{quoi} : {code} {corps}")
        j.verifier(quoi, code == attendu)

    j("\n## Programme sans utilisateur")
    import os
    import subprocess
    r = subprocess.run(["uv", "run", "--no-sync", "python", "06_programme.py"], cwd=EXEMPLES, capture_output=True, text=True,
                       env={**os.environ, **lire_env(EXEMPLES / ".env")})
    j(r.stdout.strip())
    j.verifier("le programme obtient ses trois réponses", r.stdout.count("200 ") == 3)
    r = httpx.post(f"http://127.0.0.1:18480/realms/{DOMAINE}/protocol/openid-connect/token",
                   data={"grant_type": "client_credentials"}, auth=("rapport-nocturne", "faux-secret"))
    j(f"mauvais secret : {r.status_code} {r.json()}")
    j.verifier("mauvais secret refusé", r.status_code == 401)

j("\n## Outils MCP ouverts")
initialiser = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {"_meta": {
    "io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientInfo": {"name": "essai", "version": "1"},
    "io.modelcontextprotocol/clientCapabilities": {}}}}
entetes = {"Accept": "application/json, text/event-stream", "MCP-Protocol-Version": "2026-07-28", "Mcp-Method": "tools/list"}
with programme(["python", "07_outils_ouverts.py"], 18503):
    r = httpx.post(OUTILS, json=initialiser, headers=entetes)
    j(f"liste des outils sans jeton : {r.status_code} {r.text[:160]}")
    j.verifier("les outils sont visibles de tous", r.status_code == 200 and "modifier_stock" in r.text)

j("\n## Outils MCP protégés")
with programme(["python", "08_outils_proteges.py"], 18503):
    r = httpx.post(OUTILS, json=initialiser, headers=entetes)
    j(f"sans jeton : {r.status_code} {r.text}\n  WWW-Authenticate: {r.headers['www-authenticate']}")
    j.verifier("sans jeton : 401 et adresse de la fiche du serveur", r.status_code == 401 and "resource_metadata" in r.headers["www-authenticate"])
    j("fiche du serveur : " + httpx.get("http://127.0.0.1:18503/.well-known/oauth-protected-resource/mcp").text)
    r = httpx.post(OUTILS, json=initialiser, headers=entetes | {"Authorization": f"Bearer {camille}"})
    j(f"jeton de Camille destiné à l'API : {r.status_code} {r.text}")
    j.verifier("un jeton destiné à une autre application est refusé", r.status_code == 401)
    retour = {"client": "client-outils", "retour": "http://127.0.0.1:18504/callback"}
    noah_outils = contenu(jeton("noah", scope="openid outils:lire outils:modifier", **retour)["access_token"])
    j(f"Noah demande les deux portées ; reçues : {noah_outils['scope']} ; destinataire : {noah_outils.get('aud')}")
    j.verifier("Keycloak ne donne pas à Noah les portées demandées", "outils" not in noah_outils["scope"])
    seul = jeton("camille", scope="openid outils:modifier", **retour)["access_token"]
    r = httpx.post(OUTILS, json=initialiser, headers=entetes | {"Authorization": f"Bearer {seul}"})
    j(f"jeton sans la portée outils:lire : {r.status_code} {r.text}\n  WWW-Authenticate: {r.headers.get('www-authenticate')}")
    j.verifier("portée manquante : 403 insufficient_scope", r.status_code == 403 and "insufficient_scope" in r.headers["www-authenticate"])
    sortie = client_outils("noah")
    j("client de Noah :\n" + sortie)
    j.verifier("Noah n'atteint aucun outil", "refus" in sortie and "stock :" not in sortie)
    gerant = admin.get(f"{DOMAINE}/roles/gestionnaire-stock").json()
    roles = f"{DOMAINE}/users/{admin.compte('camille')['id']}/role-mappings/realm"
    admin.request("DELETE", roles, json=[gerant])
    try:
        sortie = client_outils("camille")
        j("client de Camille, sans le rôle gestionnaire-stock :\n" + sortie)
        j.verifier("Camille lit mais ne modifie pas", "12 en stock" in sortie and "REFUSÉ" in sortie)
    finally:
        admin.post(roles, json=[gerant])
    sortie = client_outils("camille")
    j("client de Camille, avec le rôle :\n" + sortie)
    j.verifier("Camille modifie", "11 en stock" in sortie)
j.fin()
