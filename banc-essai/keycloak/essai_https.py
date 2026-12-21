"""HTTPS : Caddy placé devant Keycloak, console d'administration fermée au public. Instance jetable, 127.0.0.1 seulement.

Usage : uv run python banc-essai/keycloak/essai_https.py   (télécharge l'image officielle caddy)
"""
import os
import subprocess
import tempfile
import time
from pathlib import Path

# le certificat racine de Caddy doit être connu avant l'import des bibliothèques HTTP
CERTIFICAT = Path(tempfile.mkdtemp()) / "racine.crt"
os.environ["SSL_CERT_FILE"] = str(CERTIFICAT)
os.environ["KEYCLOAK_URL"] = "https://localhost:18443"

import httpx  # noqa: E402
import jwt  # noqa: E402
from commun import DOMAINE, OIDC, RACINE, URL, Admin, Journal, contenu, jeton  # noqa: E402
from instance import IMAGE, PROVISOIRE, docker  # noqa: E402

CADDY = "caddy:2.11.9-alpine@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0"
INTERNE = "https://localhost:18444"
j = Journal("essai-https")


def nettoyer():
    subprocess.run(["docker", "rm", "-f", "-v", "banc-kc-essai", "banc-kc-essai-caddy"], capture_output=True)
    subprocess.run(["docker", "network", "rm", "banc-kc-essai-https"], capture_output=True)


nettoyer()
try:
    docker("network", "create", "banc-kc-essai-https")
    docker("run", "-d", "--name", "banc-kc-essai", "--network", "banc-kc-essai-https", "--memory", "2g",
           "-e", f"KC_HOSTNAME={URL}", "-e", f"KC_HOSTNAME_ADMIN={INTERNE}", "-e", "KC_PROXY_HEADERS=xforwarded",
           "-e", "KC_HTTP_ENABLED=true", "-e", "KC_BOOTSTRAP_ADMIN_USERNAME=installateur", "-e", "KC_BOOTSTRAP_ADMIN_PASSWORD",
           IMAGE, "start", env={**os.environ, "KC_BOOTSTRAP_ADMIN_PASSWORD": PROVISOIRE})
    docker("run", "-d", "--name", "banc-kc-essai-caddy", "--network", "banc-kc-essai-https", "--memory", "256m",
           "-p", "127.0.0.1:18443:18443", "-p", "127.0.0.1:18444:18444",
           "-v", f"{Path(__file__).parent}/https/Caddyfile:/etc/caddy/Caddyfile:ro", CADDY)
    for _ in range(120):
        r = subprocess.run(["docker", "cp", "banc-kc-essai-caddy:/data/caddy/pki/authorities/local/root.crt", str(CERTIFICAT)],
                           capture_output=True)
        try:
            if r.returncode == 0 and httpx.get(f"{INTERNE}/realms/master", timeout=3).status_code == 200:
                break
        except httpx.HTTPError:
            pass
        time.sleep(1)
    subprocess.run(["uv", "run", "--no-sync", "python", "service/configurer.py", "--sans-secrets"], cwd=RACINE, check=True,
                   capture_output=True, env={**os.environ, "KEYCLOAK_URL": INTERNE})

    j("\n## Adresse du public")
    f = httpx.get(f"{URL}/realms/{DOMAINE}/.well-known/openid-configuration",
                  headers={"X-Forwarded-Host": "pirate.example", "X-Forwarded-Proto": "http"}).json()
    j(f"certificat accepté ; émetteur : {f['issuer']} ; page de connexion : {f['authorization_endpoint']}")
    j.verifier("tout est en HTTPS, même avec des en-têtes forgés par le visiteur",
               all(f[k].startswith("https://localhost:18443/") for k in ("issuer", "authorization_endpoint", "token_endpoint", "jwks_uri")))
    codes = {c: httpx.get(URL + c).status_code for c in ("/admin/", "/admin/master/console/", "/realms/master", "/metrics", "/health",
                                                          "/%61dmin/", "/realms/../admin/", "//admin/")}
    j(f"chemins réservés : {codes}")
    j.verifier("console et domaine master fermés au public", all(c != 200 and c != 302 for c in codes.values()))
    j.verifier("domaine des applications ouvert", httpx.get(f"{URL}/realms/{DOMAINE}").status_code == 200)
    try:
        httpx.get("http://localhost:18443/realms/" + DOMAINE)
        clair = httpx.get("http://localhost:18443/realms/" + DOMAINE).status_code
    except httpx.HTTPError as e:
        clair = type(e).__name__
    j(f"même adresse en HTTP : {clair}")
    j.verifier("rien n'est servi sans chiffrement", clair != 200)

    j("\n## Connexion")
    a = Admin(url=INTERNE)
    t = jeton("camille", secret=a.secret("interface-atelier"))["access_token"]
    lu = jwt.decode(t, jwt.PyJWKClient(f"{OIDC}/certs").get_signing_key_from_jwt(t), algorithms=["RS256"],
                    issuer=f"{URL}/realms/{DOMAINE}", audience="api-assistant")
    j(f"jeton de Camille : iss={lu['iss']}")
    j.verifier("connexion complète et jeton vérifié avec l'adresse HTTPS", contenu(t)["iss"].startswith("https://"))
    j("\n## Administration")
    r = httpx.get(f"{INTERNE}/admin/master/console/")
    j(f"console par l'adresse interne : HTTP {r.status_code}")
    j.verifier("console ouverte par l'adresse interne seulement", r.status_code == 200)
finally:
    nettoyer()
j.fin()
