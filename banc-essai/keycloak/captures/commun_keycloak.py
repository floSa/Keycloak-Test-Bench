"""Outils communs aux scénarios de captures de Keycloak (voir banc-essai/communs/session_playwright.py)."""
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE / "banc-essai/communs"))
from session_playwright import URL, Session, lire_env  # noqa: E402

COMPTES = lire_env(RACINE / "donnees/keycloak/comptes.env")
PROVISOIRE = lire_env(RACINE / "donnees/keycloak/.env")["KC_BOOTSTRAP_ADMIN_PASSWORD"]
DOMAINE = "atelier-velo"
assert URL == "http://127.0.0.1:18480", f"mauvaise instance visée : {URL}"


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
        self.aller(f"/admin/master/console/#/{realm}/{chemin}", attendre)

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
