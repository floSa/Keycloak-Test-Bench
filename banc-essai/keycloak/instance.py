"""Instances d'essai jetables de Keycloak, à côté de l'instance du manuel : conteneur banc-kc-essai, port 18481."""
import os
import subprocess
import time
from contextlib import contextmanager

import httpx
from commun import RACINE, lire_env

IMAGE = "quay.io/keycloak/keycloak:26.8.4@sha256:d6fa62cdbf02f731d58ecc23d26dc90d3696a7bd839d6452189ad19b454bb165"
URL_ESSAI = "http://127.0.0.1:18481"
PROVISOIRE = lire_env(RACINE / "donnees/keycloak/.env")["KC_BOOTSTRAP_ADMIN_PASSWORD"]


def docker(*a, **k):
    return subprocess.run(["docker", *a], check=True, text=True, capture_output=True, **k).stdout.strip()


def attendre(url=URL_ESSAI, secondes=120):
    t0 = time.time()
    while time.time() - t0 < secondes:
        try:
            if httpx.get(f"{url}/realms/master", timeout=3).status_code == 200:
                return time.time() - t0
        except httpx.HTTPError:
            pass
        time.sleep(0.5)
    raise TimeoutError(url)


def lancer(*options, nom="installateur", mot_de_passe=PROVISOIRE, reseau_hote=False, variables=None):
    """Lance banc-kc-essai. reseau_hote : Keycloak n'écoute que sur 127.0.0.1 mais joint les programmes de la machine."""
    port = ["--network", "host", "-e", "KC_HTTP_HOST=127.0.0.1", "-e", "KC_HTTP_PORT=18481"] if reseau_hote \
        else ["-p", "127.0.0.1:18481:8080"]
    reglages = [x for k, v in (variables or {}).items() for x in ("-e", f"{k}={v}")]
    docker("run", "-d", "--name", "banc-kc-essai", "--memory", "2g", *port, *reglages, "-e", "KC_BOOTSTRAP_ADMIN_USERNAME",
           "-e", "KC_BOOTSTRAP_ADMIN_PASSWORD", IMAGE, *options,
           env={**os.environ, "KC_BOOTSTRAP_ADMIN_USERNAME": nom, "KC_BOOTSTRAP_ADMIN_PASSWORD": mot_de_passe})
    return attendre()


def supprimer():
    subprocess.run(["docker", "rm", "-f", "-v", "banc-kc-essai"], capture_output=True)


@contextmanager
def instance(*options, **k):
    supprimer()
    try:
        lancer(*options, **k)
        yield URL_ESSAI
    finally:
        supprimer()


def configurer():
    """Même domaine que l'instance du manuel, créé par service/configurer.py."""
    subprocess.run(["uv", "run", "--no-sync", "python", "service/configurer.py", "--sans-secrets"], cwd=RACINE, check=True,
                   capture_output=True, env={**os.environ, "KEYCLOAK_URL": URL_ESSAI})
