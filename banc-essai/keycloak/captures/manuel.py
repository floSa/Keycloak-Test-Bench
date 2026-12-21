"""Scénarios du manuel : un par chapitre, chaque étape faite à la souris puis capturée et annotée.

Ordre à respecter, sur une installation neuve : chaque chapitre s'appuie sur ce que le précédent a créé.
Usage : uv run python banc-essai/keycloak/captures/manuel.py 03-premiers-pas 04-streamlit …
"""
import os
import re
import secrets
import subprocess
import sys

from commun_keycloak import (API, Admin, COMPTES, EXEMPLES, PROVISOIRE, STREAMLIT, URL, Keycloak, motif,  # noqa: F401
                             programme)
from playwright.sync_api import sync_playwright

ROLE = "utilisateur-assistant"
OUTILS = "http://127.0.0.1:18503/mcp"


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


def demander(s, question):
    """Pose une question dans l'interface Streamlit."""
    champ = s.pg.get_by_placeholder("Poser une question sur le stock")
    champ.fill(question)
    champ.press("Enter")
    s.pg.wait_for_timeout(2000)


def interrupteur(s, ident):
    """Clique sur un interrupteur de la console (la case réelle est masquée)."""
    s.pg.locator("label", has=s.id(ident)).first.click()


def creer_client(s, nom, numero, capacites, adresses):
    """Assistant « Create client » en trois pages. Rend les numéros de captures utilisés."""
    s.id("nav-item-clients").click()
    s.id("createClient").click()
    s.id("clientId").fill(nom)
    if numero == 3:
        s.ecran("03-nouveau-client", [(s.id("clientId"), "Client ID"), (s.bouton("Next"), "Next")])
    s.bouton("Next").click()
    s.pg.wait_for_timeout(800)
    capacites()
    s.bouton("Next").click()
    s.pg.wait_for_timeout(800)
    adresses()
    s.bouton("Save").click()
    s.onglet("Settings").wait_for()
    s.pg.wait_for_timeout(1500)


def lire_secret(s, client, nom_ecran):
    """Onglet Credentials : secret masqué à l'écran, lu pour le fichier local de l'exemple."""
    s.onglet("Credentials").click()
    s.pg.wait_for_timeout(1500)
    s.ecran(nom_ecran, [(s.onglet("Credentials"), "Credentials"),
                        (s.bouton("Copy to clipboard", False).first, "copier")])
    s.bouton(motif("show|reveal"), False).last.click()
    s.pg.wait_for_timeout(500)
    return s.pg.locator("#kc-client-secret, [data-testid=kc-client-secret], input[id*=secret]").first.input_value()


def interface(s):
    # sans protection
    with programme([*STREAMLIT, "01_interface_ouverte.py"], 18501):
        s.pg.goto("http://127.0.0.1:18501")
        demander(s, "Combien de pneus ?")
        s.ecran("01-ouverte", [(s.vu(motif("12 en stock")).first, "réponse"),
                               (s.pg.get_by_placeholder("Poser une question sur le stock"), "question")])
    # déclaration de l'interface dans Keycloak
    s.connexion()
    s.console("clients")
    s.ecran("02-clients", [(s.id("nav-item-clients"), "Clients"), (s.id("createClient"), "Create client")])

    def capacites():
        interrupteur(s, "authentication")
        s.ecran("04-capacites", [(s.pg.locator("label", has=s.id("authentication")).first, "Client authentication"),
                                 (s.vu("Standard flow").first, "Standard flow"), (s.bouton("Next"), "Next")])

    def adresses():
        s.id("redirectUris0").fill("http://127.0.0.1:18501/oauth2callback")
        s.ecran("05-adresse-de-retour", [(s.id("redirectUris0"), "Valid redirect URIs"), (s.bouton("Save"), "Save")])

    creer_client(s, "interface-atelier", 3, capacites, adresses)
    secret = lire_secret(s, "interface-atelier", "06-secret")
    modele = (EXEMPLES / ".streamlit/secrets.toml.example").read_text()
    for valeur in (secrets.token_hex(32), secret):  # dans l'ordre du fichier : cookie, puis client
        modele = modele.replace('"à-remplacer"', f'"{valeur}"', 1)
    fichier = EXEMPLES / ".streamlit/secrets.toml"
    fichier.touch(0o600)
    fichier.write_text(modele)
    # avec protection
    s.nouveau_contexte()
    with programme([*STREAMLIT, "02_interface_protegee.py"], 18501):
        s.pg.goto("http://127.0.0.1:18501")
        s.bouton("Se connecter").wait_for()
        s.ecran("07-reservee", [(s.bouton("Se connecter"), "Se connecter")])
        s.bouton("Se connecter").click()
        s.pg.locator("#username").wait_for()
        print("demande de connexion :", s.pg.url.split("&state")[0])
        s.identifier("camille", "mauvais-mot-de-passe")
        s.pg.wait_for_timeout(1000)
        s.ecran("08-refus", [(s.vu(motif("Invalid username or password")).first, "Invalid username or password.")])
        s.identifier("camille", COMPTES["CAMILLE_MOT_DE_PASSE"])
        s.vu(motif("Connecté")).first.wait_for()
        demander(s, "Combien de pneus ?")
        s.ecran("09-connectee", [(s.vu(motif("Connecté : ")).first, "Connecté"), (s.bouton("Se déconnecter"), ""),
                                 (s.vu(motif("12 en stock")).first, "réponse")])
        s.bouton("Se déconnecter").click()
        s.bouton("Se connecter").wait_for()
        s.bouton("Se connecter").click()
        s.pg.locator("#username").wait_for()
        print("après déconnexion, Keycloak redemande le mot de passe")


def nouvelle_portee(s, nom, description, destinataire, visible=False, ecrans=()):
    """Client scopes › Create client scope, puis Mappers › Audience. ecrans : noms des trois captures, ou rien."""
    s.id("nav-item-client-scopes").click()
    s.lien("Create client scope").or_(s.bouton("Create client scope")).first.click()
    s.id("name").fill(nom)
    s.id("description").fill(description)
    if visible:
        interrupteur(s, "attributes.include.in.token.scope")
    if ecrans:
        s.ecran(ecrans[0], [(s.id("nav-item-client-scopes"), "Client scopes"), (s.id("name"), "Name"),
                            *([(s.pg.locator("label", has=s.id("attributes.include.in.token.scope")).first,
                                "Include in token scope")] if visible else []),
                            (s.id("save"), "Save")])
    s.id("save").click()
    s.onglet("Mappers").wait_for()
    s.pg.wait_for_timeout(1500)
    s.onglet("Mappers").click()
    s.id("configure-a-new-mapper-empty-action").click()
    s.pg.wait_for_timeout(1500)
    if len(ecrans) > 2:
        s.ecran(ecrans[1], [(s.pg.get_by_role("dialog").get_by_text("Audience", exact=True).first, "Audience")])
    s.pg.get_by_role("dialog").get_by_text("Audience", exact=True).first.click()
    s.id("name").fill("destinataire")
    s.id("included.custom.audience").fill(destinataire)
    if ecrans:
        s.ecran(ecrans[-1], [(s.id("name"), "Name"), (s.id("included.custom.audience"), "Included Custom Audience"),
                             (s.pg.locator("label", has=s.id("access.token.claim")).first, "Add to access token"),
                             (s.id("save"), "Save")])
    s.id("save").click()
    s.pg.wait_for_timeout(1500)


def ajouter_portees(s, client, portees, genre, ecran=None):
    """Clients › client › Client scopes › Add client scope."""
    s.id("nav-item-clients").click()
    s.lien(client).click()
    s.onglet("Settings").wait_for()
    s.onglet("Client scopes").click()
    s.bouton("Add client scope").click()
    s.pg.wait_for_timeout(1500)
    lignes = [s.dialogue().get_by_role("row").filter(has_text=p) for p in portees]
    for ligne in lignes:
        ligne.get_by_role("checkbox").check()
    ajouter = s.dialogue().get_by_role("button", name="Add", exact=True)
    if ecran:
        s.ecran(ecran, [*[(x, p) for x, p in zip(lignes, portees)], (ajouter, "Add")])
    ajouter.click()
    s.pg.get_by_role("menuitem", name=genre).click()
    s.pg.wait_for_timeout(1500)


def se_connecter(s, nom):
    """Interface Streamlit : bouton de connexion, puis page de Keycloak."""
    s.pg.goto("http://127.0.0.1:18501")
    s.bouton("Se connecter").click()
    s.pg.locator("#username").wait_for()
    s.identifier(nom, COMPTES[f"{nom.upper()}_MOT_DE_PASSE"])
    s.vu(motif("Connecté : ")).first.wait_for()


def api(s):
    with programme([*API, "04_api_protegee:app"], 18502), programme([*STREAMLIT, "05_interface_vers_api.py"], 18501):
        # le jeton n'indique pas encore l'API comme destinataire
        se_connecter(s, "camille")
        demander(s, "Combien de pneus ?")
        s.ecran("01-jeton-refuse", [(s.vu(motif("API refuse ce jeton")).first, "refus")])
        s.nouveau_contexte()
        s.connexion()
        s.console("clients")
        nouvelle_portee(s, "api-assistant", "Jeton destiné à l'API de l'assistant", "api-assistant",
                        ecrans=("02-nouvelle-portee", "03-type", "04-destinataire"))
        ajouter_portees(s, "interface-atelier", ["api-assistant"], "Default", "05-ajouter-la-portee")
        s.nouveau_contexte()
        se_connecter(s, "camille")
        demander(s, "Combien de pneus ?")
        s.ecran("06-camille", [(s.vu(motif("Connecté : ")).first, "Connecté"), (s.vu(motif("12 en stock")).first, "réponse")])
        s.nouveau_contexte()
        se_connecter(s, "noah")
        demander(s, "Combien de pneus ?")
        s.ecran("07-noah", [(s.vu(motif("Connecté : ")).first, "Connecté"),
                            (s.vu(motif("pas le droit")).first, "refus")])


def lancer(commande, **env):
    """Lance un exemple jusqu'au bout et rend ce qu'il affiche."""
    r = subprocess.run(["uv", "run", "--no-sync", *commande], cwd=EXEMPLES, text=True, capture_output=True,
                       env={**os.environ, **env})
    print(r.stdout + r.stderr[-600:], flush=True)
    return r.stdout


def programme_sans_utilisateur(s):
    s.connexion()
    s.console("clients")

    def capacites():
        interrupteur(s, "authentication")
        s.id("standard").uncheck()
        s.id("service-account").check()
        s.ecran("01-capacites", [(s.pg.locator("label", has=s.id("authentication")).first, "Client authentication"),
                                 (s.vu("Standard flow").first, "Standard flow"),
                                 (s.vu("Service account roles").first, "Service account roles"),
                                 (s.bouton("Next"), "Next")])

    creer_client(s, "rapport-nocturne", 6, capacites, lambda: None)
    secret = lire_secret(s, "rapport-nocturne", "02-secret")
    fichier = EXEMPLES / ".env"
    fichier.touch(0o600)
    fichier.write_text(f"RAPPORT_SECRET={secret}\n")
    ajouter_portees(s, "rapport-nocturne", ["api-assistant"], "Default")
    with programme([*API, "04_api_protegee:app"], 18502):
        assert "403" in lancer(["python", "06_programme.py"], RAPPORT_SECRET=secret)
        s.onglet("Service account roles").click()
        s.pg.wait_for_timeout(1000)
        s.bouton(motif("^Assign role$"), False).first.click()
        s.pg.get_by_role("menuitem", name="Realm roles").click()
        s.pg.wait_for_timeout(1500)
        ligne = s.pg.get_by_role("dialog").get_by_role("row").filter(has_text=ROLE)
        ligne.get_by_role("checkbox").check()
        s.ecran("03-role-du-programme", [(ligne, ROLE), (s.id("assign"), "Assign")])
        s.id("assign").click()
        s.pg.wait_for_timeout(1500)
        assert "200" in lancer(["python", "06_programme.py"], RAPPORT_SECRET=secret)


def limiter_portee(s, portee, role, ecran=None):
    """Client scopes › portée › Scope › Assign role : la portée n'est donnée qu'aux personnes qui ont ce rôle."""
    s.id("nav-item-client-scopes").click()
    s.pg.wait_for_timeout(1500)
    recherche = s.pg.get_by_placeholder(motif("Search"))  # la liste n'affiche que dix lignes par page
    recherche.fill(portee)
    recherche.press("Enter")
    s.lien(portee).click()
    s.pg.wait_for_timeout(1000)
    s.onglet("Scope").click()
    s.bouton(motif("^Assign role$"), False).first.click()
    s.pg.get_by_role("menuitem", name="Realm roles").click()
    s.pg.wait_for_timeout(1500)
    s.pg.get_by_role("dialog").get_by_role("row").filter(has_text=role).get_by_role("checkbox").check()
    s.id("assign").click()
    s.pg.wait_for_timeout(1500)
    if ecran:
        s.ecran(ecran, [(s.onglet("Scope"), "Scope"), (s.pg.get_by_role("row").filter(has_text=role), role)])


def client_outils(s, nom):
    """Lance le client MCP, fait la connexion dans un navigateur vierge et rend la sortie du programme."""
    s.nouveau_contexte()
    p = subprocess.Popen(["uv", "run", "--no-sync", "python", "-u", "09_client_outils.py"], cwd=EXEMPLES, text=True,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env={**os.environ, "BROWSER": "true"})
    lues = []
    for ligne in p.stdout:
        lues.append(ligne)
        if adresse := re.search(r"http://127.0.0.1:18480\S+", ligne):
            break
    s.pg.goto(adresse.group())
    s.pg.locator("#username").wait_for()
    s.identifier(nom, COMPTES[f"{nom.upper()}_MOT_DE_PASSE"])
    s.pg.wait_for_timeout(2500)
    suite = p.communicate(timeout=30)[0]
    print(nom, ":", suite[-900:], flush=True)
    return suite


def outils(s):
    s.connexion()
    s.console("roles/new", attendre=s.id("name"))
    s.id("name").fill("gestionnaire-stock")
    s.id("description").fill("Peut modifier le stock")
    s.id("save").click()
    s.pg.wait_for_timeout(1500)
    nouvelle_portee(s, "outils:lire", "Lire le stock par les outils", OUTILS, True, ("01-portee", "02-destinataire"))
    nouvelle_portee(s, "outils:modifier", "Modifier le stock par les outils", OUTILS, True)
    limiter_portee(s, "outils:lire", ROLE, "03-role-exige")
    limiter_portee(s, "outils:modifier", "gestionnaire-stock")

    def capacites():
        interrupteur(s, "pkce-required")
        s.pg.set_viewport_size({"width": 1440, "height": 1000})  # page plus haute que l'écran : pastilles décalées sinon
        s.ecran("04-client-public", [(s.pg.locator("label", has=s.id("authentication")).first, "Client authentication"),
                                     (s.vu("Standard flow").first, "Standard flow"),
                                     (s.pg.locator("label", has=s.id("pkce-required")).first, "Require PKCE"),
                                     (s.bouton("Next"), "Next")])

    creer_client(s, "client-outils", 7, capacites,
                 lambda: s.id("redirectUris0").fill("http://127.0.0.1:18504/callback"))
    ajouter_portees(s, "client-outils", ["outils:lire", "outils:modifier"], "Optional", "05-portees-du-client")
    with programme(["python", "08_outils_proteges.py"], 18503):
        client_outils(s, "camille")
        client_outils(s, "noah")
        # Camille devient gestionnaire du stock
        s.nouveau_contexte()
        s.connexion()
        s.console("users")
        s.lien("camille").click()
        choisir_role(s, "gestionnaire-stock")
        s.id("assign").click()
        s.pg.wait_for_timeout(1500)
        client_outils(s, "camille")


def duree_jeton(secondes):
    """Durée des jetons de l'interface, par l'API d'administration ; vide : réglage du domaine (5 minutes)."""
    a = Admin()
    c = a.client("interface-atelier")
    a.put(f"atelier-velo/clients/{c['id']}", json={**c, "attributes": {**c["attributes"], "access.token.lifespan": secondes}})


def erreurs(s):
    s.pg.goto(f"{URL}/realms/atelier-velo/protocol/openid-connect/auth?response_type=code&scope=openid"
              "&client_id=interface-atelier&redirect_uri=http://localhost:18501/oauth2callback")
    s.ecran("01-adresse-de-retour", [(s.vu(motif("Invalid parameter: redirect_uri")).first, "message")])
    with programme([*API, "04_api_protegee:app"], 18502), programme([*STREAMLIT, "05_interface_vers_api.py"], 18501):
        duree_jeton("3")
        try:
            se_connecter(s, "camille")
            s.pg.wait_for_timeout(4000)
            demander(s, "Combien de pneus ?")
            s.ecran("02-jeton-expire", [(s.vu(motif("Connecté : ")).first, "Connecté"),
                                        (s.vu(motif("API refuse ce jeton")).first, "refus"),
                                        (s.bouton("Se reconnecter"), "Se reconnecter")])
        finally:
            duree_jeton("")
        s.bouton("Se reconnecter").click()
        s.pg.wait_for_timeout(3000)
        demander(s, "Combien de pneus ?")
        s.vu(motif("en stock")).first.wait_for()
        print("reconnexion sans mot de passe : réponse obtenue")
        # compte désactivé pendant que la page est ouverte
        personne, pages = s.pg, s.ctx
        s.ctx = s.b.new_context(viewport={"width": 1440, "height": 900}, locale="fr-FR")
        s.pg = s.ctx.new_page()
        s.pg.set_default_timeout(15000)
        s.connexion()
        s.console("users")
        s.lien("camille").click()
        s.pg.wait_for_timeout(1500)
        interrupteur(s, "user-enabled-switch") if s.id("user-enabled-switch").count() else \
            s.pg.locator("label", has=s.pg.locator("#camille-switch, [id$=switch]")).first.click()
        s.pg.wait_for_timeout(500)
        if s.id("confirm").count():
            s.id("confirm").click()
        s.pg.wait_for_timeout(1500)
        s.ecran("03-desactiver", [(s.vu("Disabled").or_(s.vu("Enabled")).first, "Enabled")])
        console, consoles = s.pg, s.ctx
        s.pg, s.ctx = personne, pages
        try:
            s.pg.reload()
            s.vu(motif("Connecté : ")).first.wait_for()
            demander(s, "Combien de selles ?")
            s.ecran("04-toujours-connectee", [(s.vu(motif("Connecté : ")).first, "Connecté"),
                                              (s.vu(motif("en stock")).first, "réponse")])
        finally:
            a = Admin()
            c = a.compte("camille")
            a.put(f"atelier-velo/users/{c['id']}", json={**c, "enabled": True})
        s.ctx.close()
        s.pg, s.ctx = console, consoles
    essais_repetes(s)


def essais_repetes(s):
    s.chapitre = "08-erreurs-qui-coutent-cher"
    Admin().put("atelier-velo", json={"bruteForceProtected": False})  # état d'un domaine neuf
    s.console("realm-settings/security-defenses")
    s.onglet("Security defenses").click()
    s.onglet("Brute force detection").click()
    s.pg.wait_for_timeout(1000)
    s.vu("Disabled").last.click()
    s.vu("Lockout temporarily").last.click()
    s.pg.set_viewport_size({"width": 1440, "height": 1200})  # page plus haute que l'écran : pastilles décalées sinon
    s.pg.wait_for_timeout(800)
    s.ecran("05-essais-repetes", [(s.onglet("Security defenses"), "Security defenses"),
                                  (s.onglet("Brute force detection"), "Brute force detection"),
                                  (s.vu("Lockout temporarily").first, "Brute Force Mode"),
                                  (s.bouton("Save").last, "Save")])
    s.bouton("Save").last.click()
    s.pg.wait_for_timeout(1500)


def http_sur_le_reseau(s):
    """Keycloak ouvert en HTTP sous un autre nom que 127.0.0.1 : la connexion échoue. Instance jetable."""
    sys.path.insert(0, str(EXEMPLES.parent / "keycloak"))
    from instance import instance
    s.chapitre = "11-en-cas-de-probleme"
    with instance("start-dev"):
        s.b.close()
        s.b = s.p.chromium.launch(args=["--host-resolver-rules=MAP keycloak.atelier.example 127.0.0.1"])
        s.ctx = s.b.new_context(viewport={"width": 1440, "height": 900}, locale="fr-FR")
        s.pg = s.ctx.new_page()
        s.pg.goto("http://keycloak.atelier.example:18481/realms/master/account/")
        s.pg.wait_for_timeout(5000)
        if s.pg.locator("#username").count():
            s.identifier("installateur", PROVISOIRE)
            s.pg.wait_for_timeout(3000)
        s.ecran("01-http-sur-le-reseau", [])
        print(s.pg.url[:90], s.pg.inner_text("body")[:300])


def roles_du_jeton(s):
    """« Full scope allowed » coupé pour l'interface, puis rôle utile ajouté à la portée ; réglages remis à la fin."""
    s.chapitre = "08-erreurs-qui-coutent-cher"
    a = Admin()
    interface, portee = a.client("interface-atelier"), a.portee("api-assistant")["id"]
    s.connexion()
    try:
        s.console("clients")
        s.lien("interface-atelier").click()
        s.onglet("Settings").wait_for()
        s.onglet("Client scopes").click()
        s.pg.wait_for_timeout(1000)
        s.lien("interface-atelier-dedicated").click()
        s.pg.wait_for_timeout(1000)
        s.onglet("Scope").click()
        s.pg.wait_for_timeout(1000)
        s.vu("Full scope allowed").first.wait_for()
        interrupteur = s.pg.locator("main label").filter(has=s.pg.locator("input[type=checkbox]")).first
        interrupteur.click()
        s.pg.wait_for_timeout(1500)
        s.ecran("06-roles-du-jeton", [(s.onglet("Scope"), "Scope"), (interrupteur, "Full scope allowed")])
        limiter_portee(s, "api-assistant", ROLE, "07-role-de-la-portee")
        assert not Admin().client("interface-atelier")["fullScopeAllowed"]
        with programme([*API, "04_api_protegee:app"], 18502), programme([*STREAMLIT, "05_interface_vers_api.py"], 18501):
            for nom, attendu in (("camille", "12 en stock"), ("noah", "API refuse ce jeton")):
                s.nouveau_contexte()
                se_connecter(s, nom)
                demander(s, "Combien de pneus ?")
                s.vu(motif(attendu)).first.wait_for()
                print(nom, ":", attendu)
    finally:
        a = Admin()
        a.put(f"atelier-velo/clients/{interface['id']}", json=interface)
        a.request("DELETE", f"atelier-velo/client-scopes/{portee}/scope-mappings/realm",
                  json=[a.get(f"atelier-velo/roles/{ROLE}").json()])


def exploiter(s):
    s.connexion()
    s.onglet("Server info").click()
    s.pg.wait_for_timeout(1000)
    s.ecran("01-version", [(s.onglet("Server info"), "Server info"), (s.vu("26.8.4").first, "Version")])
    s.console("realm-settings/events")
    s.onglet("Events").click()
    s.pg.wait_for_timeout(1000)
    s.onglet("User events settings").click()
    s.pg.wait_for_timeout(1000)
    interrupteur(s, "eventsEnabled")
    s.pg.wait_for_timeout(500)
    s.ecran("02-garder-les-evenements", [(s.onglet("User events settings"), "User events settings"),
                                         (s.pg.locator("label", has=s.id("eventsEnabled")).first, "Save events"),
                                         (s.bouton("Save").first, "Save")])
    s.bouton("Save").first.click()
    s.pg.wait_for_timeout(1500)
    if s.id("confirm").count():
        s.id("confirm").click()
    for mdp in ("mauvais", COMPTES["CAMILLE_MOT_DE_PASSE"]):
        ctx = s.b.new_context()
        page = ctx.new_page()
        page.goto(f"{URL}/realms/atelier-velo/account/")
        page.locator("#username").fill("camille")
        page.locator("#password").fill(mdp)
        page.locator("#kc-login").click()
        page.wait_for_timeout(2500)
        ctx.close()
    s.id("nav-item-events").click()
    s.pg.wait_for_timeout(2000)
    s.ecran("03-evenements", [(s.id("nav-item-events"), "Events"), (s.vu(motif("^LOGIN_ERROR$|^Login error$")).first, "Login error")])
    s.id("nav-item-sessions").click()
    s.pg.wait_for_timeout(2000)
    s.ecran("04-sessions", [(s.id("nav-item-sessions"), "Sessions"), (s.vu("camille").first, "camille")])


SCENARIOS = {"03-premiers-pas": premiers_pas, "03-domaine": domaine, "04-proteger-une-interface": interface,
             "05-proteger-une-api": api,
             "06-programme-sans-utilisateur": programme_sans_utilisateur, "07-proteger-des-outils-mcp": outils, "08-erreurs-qui-coutent-cher": erreurs, "08-roles-du-jeton": roles_du_jeton,
             "09-exploiter": exploiter, "11-http": http_sur_le_reseau}

if __name__ == "__main__":
    with sync_playwright() as p:
        for nom in sys.argv[1:] or SCENARIOS:
            s = Keycloak(p, nom)
            s.p = p
            try:
                SCENARIOS[nom](s)
            except Exception:
                s.pg.screenshot(path="donnees/echec.png")
                raise
            finally:
                s.fermer()
