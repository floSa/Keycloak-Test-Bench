"""Outils communs aux essais : connexion d'une personne sans navigateur, lancement des exemples, enregistrement."""
import base64
import hashlib
import html
import json
import os
import re
import secrets
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urljoin, urlsplit

import httpx

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "service"))
from admin import COMPTES, DOMAINE, URL, Admin, lire_env  # noqa: E402,F401

EXEMPLES = RACINE / "banc-essai/exemples"
RESULTATS = RACINE / "banc-essai/resultats/keycloak"
OIDC = f"{URL}/realms/{DOMAINE}/protocol/openid-connect"
API = "http://127.0.0.1:18502"
OUTILS = "http://127.0.0.1:18503/mcp"


def contenu(jeton):
    """Lit un jeton sans le vérifier (pour l'affichage seulement)."""
    corps = jeton.split(".")[1]
    return json.loads(base64.urlsafe_b64decode(corps + "=" * (-len(corps) % 4)))


def ouvrir_session(adresse, nom, mot_de_passe=None):
    """Fait ce que fait un navigateur : page de connexion, formulaire. Rend la réponse qui suit le formulaire."""
    page = httpx.get(adresse, follow_redirects=True, timeout=20)
    formulaire = re.search(r'<form[^>]*id="kc-form-login"[^>]*action="([^"]+)"', page.text)
    if not formulaire:
        return page
    # cookies marqués « Secure » même en HTTP : un navigateur les accepte pour 127.0.0.1, httpx non ; les renvoyer à la main
    cookies = "; ".join(c.split(";", 1)[0] for c in page.headers.get_list("set-cookie"))
    r = httpx.post(html.unescape(formulaire.group(1)), headers={"Cookie": cookies}, timeout=20,
                   data={"username": nom, "password": mot_de_passe or COMPTES[f"{nom.upper()}_MOT_DE_PASSE"]})
    if "execution=OAUTH_GRANT" in r.headers.get("location", ""):  # Keycloak demande l'accord de la personne : accepter
        page = httpx.get(r.headers["location"], headers={"Cookie": cookies})
        action = html.unescape(re.search(r'action="([^"]+consent[^"]*)"', page.text).group(1))
        caches = dict(re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)"', page.text))
        r = httpx.post(urljoin(str(page.url), action), headers={"Cookie": cookies}, data={**caches, "accept": "Yes"})
    return r


def jeton(nom, client="interface-atelier", retour="http://127.0.0.1:18501/oauth2callback", scope="openid",
          secret=None, oidc=OIDC, mot_de_passe=None, **parametres):
    """Connexion complète d'une personne (code, puis échange). Rend la réponse du point « token »."""
    verificateur = secrets.token_urlsafe(48)
    defi = base64.urlsafe_b64encode(hashlib.sha256(verificateur.encode()).digest()).rstrip(b"=").decode()
    r = ouvrir_session(f"{oidc}/auth?" + urlencode({
        "client_id": client, "redirect_uri": retour, "response_type": "code", "scope": scope, "state": "x",
        "code_challenge": defi, "code_challenge_method": "S256", **parametres}), nom, mot_de_passe)
    suite = parse_qs(urlsplit(r.headers.get("location", "")).query)
    if "code" not in suite:
        return {"error": suite.get("error", [f"HTTP {r.status_code}"])[0],
                "error_description": suite.get("error_description", [""])[0]}
    return httpx.post(f"{oidc}/token", data={
        "grant_type": "authorization_code", "code": suite["code"][0], "redirect_uri": retour, "client_id": client,
        "code_verifier": verificateur, **({"client_secret": secret} if secret else {}), **parametres}).json()


def questionner(jeton_acces=None, question="Combien de pneus ?", adresse=API):
    entetes = {"Authorization": f"Bearer {jeton_acces}"} if jeton_acces else {}
    r = httpx.post(f"{adresse}/question", json={"question": question}, headers=entetes)
    return r.status_code, r.json()


@contextmanager
def programme(commande, port, dossier=EXEMPLES, **env):
    """Lance un exemple, attend son port, puis l'arrête."""
    journal = open(RACINE / f"donnees/exemple-{port}.log", "w")
    p = subprocess.Popen(["uv", "run", "--no-sync", *commande], cwd=dossier, stdout=journal, stderr=journal,
                         env={**os.environ, **env}, start_new_session=True)
    try:
        for _ in range(100):
            with socket.socket() as s:
                if s.connect_ex(("127.0.0.1", port)) == 0:
                    break
            if p.poll() is not None:
                raise RuntimeError(f"{commande} s'est arrêté : voir {journal.name}")
            time.sleep(0.2)
        yield p
    finally:
        os.killpg(p.pid, 15)
        p.wait(10)


def client_outils(nom):
    """Lance 09_client_outils.py et joue le rôle du navigateur. Rend ce que le programme affiche."""
    p = subprocess.Popen(["uv", "run", "--no-sync", "python", "-u", "09_client_outils.py"], cwd=EXEMPLES, text=True,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env={**os.environ, "BROWSER": "true"})
    for ligne in p.stdout:
        if adresse := re.search(r"http://127.0.0.1:18480\S+", ligne):
            httpx.get(ouvrir_session(adresse.group(), nom).headers["location"])
            break
    return p.communicate(timeout=30)[0].strip()


class Journal:
    """Affiche et enregistre les lignes d'un essai ; compte les vérifications."""

    def __init__(self, nom):
        self.fichier = RESULTATS / f"{nom}-{time.strftime('%F')}.txt"
        self.lignes, self.echecs, self.total = [], 0, 0
        self(f"# {nom}, {time.strftime('%F %H:%M')}")

    def __call__(self, ligne=""):
        print(ligne, flush=True)
        self.lignes.append(str(ligne))

    def verifier(self, quoi, vrai):
        self.total += 1
        self.echecs += not vrai
        self(f"  {'conforme' if vrai else 'ÉCART'} : {quoi}")

    def fin(self):
        self(f"\n{self.total - self.echecs} vérification(s) conformes sur {self.total}")
        self.fichier.write_text("\n".join(self.lignes) + "\n")
        sys.exit(1 if self.echecs else 0)
