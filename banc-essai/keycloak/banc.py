"""Mesures : temps ajouté par requête, obtention d'un jeton, connexion, démarrage, mémoire.

Usage : uv run python banc-essai/keycloak/banc.py
"""
import base64
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
from commun import API, DOMAINE, EXEMPLES, OIDC, RACINE, URL, Admin, jeton, lire_env, programme

sys.path.insert(0, str(RACINE / "banc-essai/communs/banc"))
from mesures import ecrire_resultat, pct  # noqa: E402

a = Admin()
secret = a.secret("interface-atelier")
rapport = lire_env(EXEMPLES / ".env")["RAPPORT_SECRET"]
mesures = {}


def memoire():
    s = subprocess.run(["docker", "stats", "--no-stream", "--format", "{{.Name}} {{.MemUsage}}", "banc-kc-keycloak", "banc-kc-postgres"],
                       capture_output=True, text=True).stdout
    return {x.split()[0]: x.split()[1] for x in s.splitlines()}


def serie(nom, appel, n=500):
    for _ in range(20):
        appel()
    durees = []
    for _ in range(n):
        t = time.perf_counter()
        r = appel()
        durees.append((time.perf_counter() - t) * 1000)
        assert r.status_code == 200, r.text
    mesures[nom] = {"n": n, "p50_ms": round(pct(durees, 50), 2), "p95_ms": round(pct(durees, 95), 2)}
    print(nom, mesures[nom], flush=True)


# démarrage et mémoire au repos
subprocess.run(["docker", "restart", "banc-kc-keycloak"], check=True, capture_output=True)
t0 = time.time()
while True:
    try:
        if httpx.get(f"{URL}/realms/master", timeout=2).status_code == 200:
            break
    except httpx.HTTPError:
        time.sleep(0.2)
mesures["redemarrage_s"] = round(time.time() - t0, 1)
time.sleep(30)
mesures["memoire_au_repos"] = memoire()
print(mesures, flush=True)

porteur = jeton("camille", secret=secret)["access_token"]
mesures["taille_du_jeton_octets"] = len(porteur)
question = {"json": {"question": "Combien de pneus ?"}, "headers": {"Authorization": f"Bearer {porteur}"}}

with httpx.Client(timeout=20) as c:
    with programme(["uvicorn", "03_api_ouverte:app", "--port=18502", "--log-level=error"], 18502):
        serie("api_ouverte", lambda: c.post(f"{API}/question", **question))
    with programme(["uvicorn", "04_api_protegee:app", "--port=18502", "--log-level=error"], 18502):
        serie("api_protegee_signature", lambda: c.post(f"{API}/question", **question))

    # variante : Keycloak interrogé à chaque requête (introspection)
    a = Admin()  # le jeton d'administration ne vit qu'une minute
    a.post(f"{DOMAINE}/clients", json={"clientId": "api-assistant", "publicClient": False, "standardFlowEnabled": False})
    try:
        identifiants = ("api-assistant", a.secret("api-assistant"))
        source = (EXEMPLES / "04_api_protegee.py").read_text()
        debut, reste = source.split("    try:\n        return jwt.decode(", 1)
        fin = reste.split("\n\n\ndef exiger", 1)[1]
        variante = (debut.replace("import jwt\n", "import os\n\nimport httpx\nimport jwt\n").replace(
            "app = FastAPI()", "app = FastAPI()\nCLIENT = httpx.Client(auth=('api-assistant', os.environ['SECRET']))")
            + '    j = CLIENT.post(f"{EMETTEUR}/protocol/openid-connect/token/introspect", data={"token": entete.credentials}).json()\n'
              '    if not j["active"]:\n        raise HTTPException(401)\n    return j\n\n\ndef exiger' + fin)
        with tempfile.TemporaryDirectory() as dossier:
            Path(dossier, "variante.py").write_text(variante)
            Path(dossier, "agent.py").write_text((EXEMPLES / "agent.py").read_text())
            with programme([str(RACINE / ".venv/bin/python"), "-m", "uvicorn", "variante:app", "--port=18502", "--log-level=error"],
                           18502, dossier=dossier, SECRET=identifiants[1]):
                serie("api_protegee_introspection", lambda: c.post(f"{API}/question", **question))
    finally:
        a = Admin()
        a.delete(f"{DOMAINE}/clients/{a.client('api-assistant')['id']}")

    def jeton_programme():
        return c.post(f"{OIDC}/token", data={"grant_type": "client_credentials"}, auth=("rapport-nocturne", rapport))
    serie("jeton_d_un_programme", jeton_programme, 300)

    def connexion():
        r = httpx.Response(200 if "access_token" in jeton("camille", secret=secret) else 500)
        return r
    serie("connexion_complete_d_une_personne", connexion, 50)

    # charge : 8 programmes demandent des jetons en même temps
    with ThreadPoolExecutor(8) as p:
        t = time.time()
        codes = list(p.map(lambda _: jeton_programme().status_code, range(2000)))
        mesures["jetons_par_seconde_8_demandeurs"] = round(codes.count(200) / (time.time() - t))
mesures["memoire_apres_charge"] = memoire()
for nom in ("api_protegee_signature", "api_protegee_introspection"):
    mesures[nom]["ajout_p50_ms"] = round(mesures[nom]["p50_ms"] - mesures["api_ouverte"]["p50_ms"], 2)
print(mesures)
ecrire_resultat("keycloak", "defaut", {
    "version": "26.8.4", "mode": "start", "base": "PostgreSQL 18.7", "limite_memoire": "2 Go",
    "machine": "client, API et Keycloak sur la même machine", "mesures": mesures})
