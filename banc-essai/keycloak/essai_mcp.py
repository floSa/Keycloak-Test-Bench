"""Autorisation MCP du 28 juillet 2026 : ce que Keycloak couvre, réglage normal puis fonctions expérimentales.

Usage : uv run python banc-essai/keycloak/essai_mcp.py
"""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import httpx
from commun import DOMAINE, OIDC, OUTILS, URL, Admin, Journal, contenu, jeton
from instance import URL_ESSAI, configurer, instance

j = Journal("essai-mcp")
RETOUR = {"client": "client-outils", "retour": "http://127.0.0.1:18504/callback", "scope": "openid outils:lire"}


def fiche(url):
    m = httpx.get(f"{url}/.well-known/oauth-authorization-server/realms/{DOMAINE}")
    o = httpx.get(f"{url}/realms/{DOMAINE}/.well-known/openid-configuration")
    j(f"fiche RFC 8414 : HTTP {m.status_code} ; fiche OpenID : HTTP {o.status_code}")
    f = o.json()
    for cle in ("issuer", "code_challenge_methods_supported", "authorization_response_iss_parameter_supported",
                "registration_endpoint", "client_id_metadata_document_supported"):
        j(f"  {cle} : {f.get(cle, 'absent')}")
    return m, f


j("\n## 1. Réglage normal (instance du manuel)")
m, f = fiche(URL)
j.verifier("fiche publique du serveur d'autorisation (RFC 8414 et OpenID)", m.status_code == 200)
j.verifier("PKCE S256 annoncé", "S256" in f["code_challenge_methods_supported"])
j.verifier("émetteur rendu avec le code (RFC 9207)", f.get("authorization_response_iss_parameter_supported") is True)
for resource in (OUTILS, "http://autre.example/mcp"):
    r = jeton("camille", resource=resource, **RETOUR)
    j(f"resource={resource} → aud={contenu(r['access_token']).get('aud')}")
j.verifier("le paramètre resource est ignoré : même destinataire dans les deux cas", OUTILS in contenu(r["access_token"])["aud"])
r = jeton("camille", client="https://exemple.example/client.json", retour=RETOUR["retour"])
j(f"identifiant de client sous forme d'adresse (CIMD) : {r}")
j.verifier("CIMD indisponible sans la fonction expérimentale", "error" in r)
r = httpx.post(f["registration_endpoint"], json={"client_name": "inconnu", "redirect_uris": [RETOUR["retour"]]})
j(f"inscription automatique sans compte (RFC 7591) : {r.status_code} {r.text[:200]}")
j.verifier("inscription automatique fermée aux inconnus", r.status_code == 403)

j("\n## 2. Fonctions expérimentales resource-indicators et cimd (instance jetable, start-dev)")
DOCUMENT = "http://127.0.0.1:18505/client.json"


class Fiche(BaseHTTPRequestHandler):
    def do_GET(self):
        corps = json.dumps({"client_id": DOCUMENT, "client_name": "Client par document", "redirect_uris": [RETOUR["retour"]],
                            "grant_types": ["authorization_code"], "token_endpoint_auth_method": "none"}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(corps)

    def log_message(self, *a):
        pass


with instance("start-dev", "--features=resource-indicators,cimd", reseau_hote=True):
    configurer()
    oidc = OIDC.replace(URL, URL_ESSAI)
    a = Admin(url=URL_ESSAI)
    m, f = fiche(URL_ESSAI)
    r = jeton("camille", resource=OUTILS, oidc=oidc, **RETOUR)
    j(f"adresse déjà écrite par la portée outils:lire : aud={contenu(r['access_token']).get('aud') if 'access_token' in r else r}")
    j.verifier("destinataire réduit à la ressource demandée", contenu(r["access_token"]).get("aud") == OUTILS)
    r = jeton("camille", resource="http://autre.example/mcp", oidc=oidc, **RETOUR)
    j(f"ressource inconnue : {r.get('error')} : {r.get('error_description')}")
    j.verifier("une ressource inconnue est refusée (invalid_target)", r.get("error") == "invalid_target")
    # le serveur d'outils devient un client, avec son adresse ; le client MCP le vise par un mapper Audience
    a.post(f"{DOMAINE}/clients", json={"clientId": "outils-atelier", "protocol": "openid-connect", "standardFlowEnabled": False,
                                       "attributes": {"resource_url": OUTILS}})
    a.post(f"{DOMAINE}/clients/{a.client('client-outils')['id']}/protocol-mappers/models", json={
        "name": "outils-atelier", "protocol": "openid-connect", "protocolMapper": "oidc-audience-mapper",
        "config": {"included.client.audience": "outils-atelier", "access.token.claim": "true"}})
    r = jeton("camille", resource=OUTILS, oidc=oidc, **RETOUR)
    aud = contenu(r["access_token"]).get("aud") if "access_token" in r else r
    j(f"serveur d'outils déclaré : aud={aud}")
    j.verifier("le jeton ne vise que la ressource demandée", aud == OUTILS)
    r = jeton("camille", resource="http://autre.example/mcp", oidc=oidc, **RETOUR)
    j(f"autre ressource : {r.get('error')}")
    j.verifier("autre ressource refusée", r.get("error") == "invalid_target")

    # CIMD : profil et politique du guide officiel, en HTTP car tout est local
    a.put(f"{DOMAINE}/client-policies/profiles", json={"profiles": [{"name": "cimd-profile", "executors": [{
        "executor": "client-id-metadata-document", "configuration": {
            "cimd-allow-http-scheme": True, "cimd-allow-permitted-domains": ["127.0.0.1"], "cimd-restrict-same-domain": False,
            "cimd-resource-indicator-allow-list": [OUTILS]}}]}]})
    a.put(f"{DOMAINE}/client-policies/policies", json={"policies": [{"name": "cimd-policy", "enabled": True, "conditions": [{
        "condition": "client-id-uri", "configuration": {"client-id-uri-scheme": ["http"],
                                                        "client-id-uri-allow-permitted-domains": ["127.0.0.1"]}}],
        "profiles": ["cimd-profile"]}]})
    serveur = HTTPServer(("127.0.0.1", 18505), Fiche)
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    r = jeton("camille", client=DOCUMENT, retour=RETOUR["retour"], resource=OUTILS, oidc=oidc)
    c = contenu(r["access_token"]) if "access_token" in r else r
    j(f"client connu par son document : { {k: c.get(k) for k in ('azp', 'aud', 'scope')} if 'azp' in c else c}")
    j.verifier("connexion d'un client jamais déclaré, par son document", c.get("azp") == DOCUMENT)
    serveur.shutdown()
j.fin()
