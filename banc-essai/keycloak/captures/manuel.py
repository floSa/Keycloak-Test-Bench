"""Scénarios du manuel : un par chapitre, chaque étape faite à la souris puis capturée et annotée.

Ordre à respecter, sur une installation neuve : chaque chapitre s'appuie sur ce que le précédent a créé.
Usage : uv run python banc-essai/keycloak/captures/manuel.py 03-premiers-pas 04-streamlit …
"""
import sys

from commun_keycloak import COMPTES, PROVISOIRE, URL, Keycloak, motif
from playwright.sync_api import sync_playwright

ROLE = "utilisateur-assistant"


def mot_de_passe(s, valeur):
    """Onglet « Credentials » d'une fiche de compte, déjà ouverte : fixe un mot de passe définitif."""
    s.onglet("Credentials").click()
    s.bouton("Set password").click()
    s.pg.locator("#password").fill(valeur)
    s.pg.locator("#passwordConfirmation").fill(valeur)
    s.pg.locator("label", has=s.pg.locator("#temporaryPassword")).or_(
        s.pg.locator("label[for=temporaryPassword]")).first.click()


def confirmer_mot_de_passe(s):
    s.id("confirm").click()
    s.pg.get_by_role("dialog").get_by_role("button", name="Save password").click()
    s.pg.wait_for_timeout(1500)


def choisir_role(s, role):
    """Fiche de compte ouverte : onglet « Role mapping », fenêtre d'attribution d'un rôle du domaine."""
    s.id("role-mapping-tab").click()
    s.bouton(motif("^Assign role$"), False).first.click()
    s.pg.get_by_role("menuitem", name="Realm roles").click()
    s.pg.wait_for_timeout(1500)
    ligne = s.dialogue().get_by_role("row").filter(has=s.pg.get_by_role("gridcell", name=role, exact=True))
    ligne.get_by_role("checkbox").check()
    return ligne


def creer_compte(s, nom, prenom, famille):
    s.id("username").fill(nom)
    s.id("email").fill(f"{nom}@atelier-velo.example")
    s.id("firstName").fill(prenom)
    s.id("lastName").fill(famille)


def premiers_pas(s):
    # compte d'administration définitif
    s.aller("/admin/", s.pg.locator("#username"))
    s.ecran("01-connexion", [(s.pg.locator("#username"), "Username or email"), (s.pg.locator("#password"), "Password"),
                             (s.pg.locator("#kc-login"), "Sign In")])
    s.identifier("installateur", PROVISOIRE)
    s.id("nav-item-users").wait_for()
    s.pg.wait_for_timeout(2000)
    s.ecran("02-accueil", [(s.id("currentRealm"), "domaine affiché"), (s.id("nav-item-realms"), "Manage realms"),
                           (s.id("nav-item-clients"), "Clients"), (s.id("nav-item-users"), "Users"),
                           (s.id("nav-item-realm-settings"), "Realm settings"), (s.id("options-toggle"), "compte")])
    s.id("nav-item-users").click()
    s.id("add-user").click()
    s.id("username").wait_for()
    creer_compte(s, "gerante", "Lucie", "Gérante")
    s.ecran("03-compte-definitif", [(s.id("username"), "Username"), (s.id("user-creation-save"), "Create")])
    s.id("user-creation-save").click()
    s.onglet("Credentials").wait_for()
    mot_de_passe(s, COMPTES["GERANTE_MOT_DE_PASSE"])
    s.ecran("04-mot-de-passe", [(s.pg.locator("#password"), "Password"),
                                (s.pg.locator("#passwordConfirmation"), "Password confirmation"),
                                (s.pg.locator("label[for=temporaryPassword]").first, "Temporary"), (s.id("confirm"), "Save")])
    confirmer_mot_de_passe(s)
    ligne = choisir_role(s, "admin")
    s.ecran("05-role-admin", [(ligne, "admin"), (s.id("assign"), "Assign")])
    s.id("assign").click()
    s.pg.wait_for_timeout(1500)


def domaine(s):
    s.chapitre = "03-premiers-pas"
    s.connexion()
    s.id("nav-item-users").click()
    ligne = s.pg.get_by_role("row").filter(has_text="installateur")
    ligne.get_by_role("checkbox").check()
    s.ecran("06-supprimer-provisoire", [(ligne, "installateur"), (s.id("delete-user-btn"), "Delete user")])
    s.id("delete-user-btn").click()
    s.id("confirm").click()
    s.pg.wait_for_timeout(1500)
    # domaine
    s.id("nav-item-realms").click()
    s.id("add-realm").wait_for()
    s.ecran("07-domaines", [(s.id("nav-item-realms"), "Manage realms"), (s.id("add-realm"), "Create realm")])
    s.id("add-realm").click()
    s.id("realm").fill("atelier-velo")
    s.ecran("08-nouveau-domaine", [(s.id("realm"), "Realm name"), (s.bouton("Create"), "Create")])
    s.bouton("Create").click()
    s.pg.wait_for_timeout(3000)
    # rôle
    s.id("nav-item-roles").click()
    s.pg.wait_for_timeout(1500)
    s.lien("Create role").or_(s.bouton("Create role")).first.click()
    s.id("name").fill(ROLE)
    s.id("description").fill("Peut interroger l'assistant de l'atelier")
    s.ecran("09-nouveau-role", [(s.id("currentRealm"), "atelier-velo"), (s.id("nav-item-roles"), "Realm roles"),
                                (s.id("name"), "Role name"), (s.id("description"), "Description"), (s.id("save"), "Save")])
    s.id("save").click()
    s.pg.wait_for_timeout(1500)
    # comptes
    for nom, prenom, famille in (("camille", "Camille", "Martin"), ("noah", "Noah", "Petit")):
        s.console("users/add-user", attendre=s.id("username"))
        creer_compte(s, nom, prenom, famille)
        if nom == "camille":
            s.ecran("10-nouveau-compte", [(s.id("username"), "Username"), (s.id("email"), "Email"),
                                          (s.id("firstName"), "First name"), (s.id("lastName"), "Last name"),
                                          (s.id("user-creation-save"), "Create")])
        s.id("user-creation-save").click()
        s.onglet("Credentials").wait_for()
        mot_de_passe(s, COMPTES[f"{nom.upper()}_MOT_DE_PASSE"])
        confirmer_mot_de_passe(s)
        if nom == "camille":
            choisir_role(s, ROLE)
            s.id("assign").click()
            s.pg.wait_for_timeout(1500)
            s.ecran("11-role-attribue", [(s.id("role-mapping-tab"), "Role mapping"),
                                         (s.pg.get_by_role("row").filter(has_text=ROLE), ROLE)])
    # essai : camille ouvre sa page personnelle
    s.nouveau_contexte()
    s.aller("/realms/atelier-velo/account/", s.pg.locator("#username"))
    s.identifier("camille", COMPTES["CAMILLE_MOT_DE_PASSE"])
    s.vu("Personal info").first.wait_for()
    s.pg.wait_for_timeout(1500)
    s.ecran("12-espace-personnel", [(s.vu("Personal info").first, "Personal info"),
                                    (s.vu("Account security").first, "Account security")])


SCENARIOS = {"03-premiers-pas": premiers_pas, "03-domaine": domaine}

if __name__ == "__main__":
    with sync_playwright() as p:
        for nom in sys.argv[1:] or SCENARIOS:
            s = Keycloak(p, nom)
            try:
                SCENARIOS[nom](s)
            except Exception:
                s.pg.screenshot(path="donnees/echec.png")
                raise
            finally:
                s.fermer()
