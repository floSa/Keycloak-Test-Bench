"""Outils communs aux scénarios de captures de Keycloak (voir banc-essai/communs/session_playwright.py)."""
import os
import re
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE / "banc-essai/communs"))
sys.path.insert(0, str(RACINE / "service"))
from admin import Admin  # noqa: E402,F401
from session_playwright import URL, Session, lire_env  # noqa: E402

COMPTES = lire_env(RACINE / "donnees/keycloak/comptes.env")
PROVISOIRE = lire_env(RACINE / "donnees/keycloak/.env")["KC_BOOTSTRAP_ADMIN_PASSWORD"]
DOMAINE = "atelier-velo"
assert URL == "http://127.0.0.1:18480", f"mauvaise instance visée : {URL}"


EXEMPLES = RACINE / "banc-essai/exemples"
STREAMLIT = ["streamlit", "run", "--server.address=127.0.0.1", "--server.port=18501", "--server.headless=true",
             "--browser.gatherUsageStats=false"]
API = ["uvicorn", "--host=127.0.0.1", "--port=18502"]


@contextmanager
def programme(commande, port, env=None):
    """Lance un exemple du manuel, attend son port, puis l'arrête."""
    journal = open(RACINE / f"donnees/exemple-{port}.log", "w")
    p = subprocess.Popen(["uv", "run", "--no-sync", *commande], cwd=EXEMPLES, stdout=journal, stderr=journal,
                         env={**os.environ, **(env or {})}, start_new_session=True)
    try:
        for _ in range(100):
            with socket.socket() as s:
                if s.connect_ex(("127.0.0.1", port)) == 0:
                    break
            time.sleep(0.2)
        else:
            raise TimeoutError(f"{commande} ne répond pas sur {port} : voir {journal.name}")
        time.sleep(1)
        yield p
    finally:
        os.killpg(p.pid, 15)
        p.wait(10)


def motif(t):
    return re.compile(t, re.I)


class Keycloak(Session):
    """Navigateur neuf ; se connecte à la console d'administration avec le compte voulu."""

    def __init__(self, p, chapitre=None):
        super().__init__(p, chapitre)
        self.pg.set_default_timeout(15000)

    def nouveau_contexte(self):
        """Navigateur vierge : personne n'est connecté."""
        self.ctx.close()
        self.ctx = self.b.new_context(viewport={"width": 1440, "height": 900}, locale="fr-FR")
        self.pg = self.ctx.new_page()
        self.pg.set_default_timeout(15000)

    def identifier(self, nom, mot_de_passe):
        """Remplit la page de connexion de Keycloak, déjà affichée."""
        self.pg.locator("#username").fill(nom)
        self.pg.locator("#password").fill(mot_de_passe)
        self.pg.locator("#kc-login").click()

    def connexion(self, nom="gerante", mot_de_passe=None):
        self.pg.goto(URL + "/admin/")
        self.pg.locator("#username").wait_for()
        self.identifier(nom, mot_de_passe or COMPTES["GERANTE_MOT_DE_PASSE"])
        self.pg.get_by_test_id("nav-item-realms").or_(self.pg.locator("#nav-toggle")).first.wait_for()
        self.pg.wait_for_timeout(1500)

    def console(self, chemin, realm=DOMAINE, attendre=None):
        """Page de la console : /admin/master/console/#/<domaine>/<chemin>."""
        self.pg.goto(URL + f"/admin/master/console/#/{realm}/{chemin}")
        self.pg.reload()  # sans rechargement, la console garde le domaine précédent
        if attendre is not None:
            attendre.wait_for()
        self.pg.wait_for_timeout(1500)

    def bouton(self, nom, exact=True):
        return self.pg.get_by_role("button", name=nom, exact=exact)

    def lien(self, nom, exact=True):
        return self.pg.get_by_role("link", name=nom, exact=exact)

    def onglet(self, nom):
        return self.pg.get_by_role("tab", name=nom, exact=True)

    def id(self, t):
        return self.pg.get_by_test_id(t)

    def vu(self, t):
        return self.pg.get_by_text(t, exact=isinstance(t, str)).filter(visible=True)

    def dialogue(self):
        return self.pg.get_by_role("dialog").last
