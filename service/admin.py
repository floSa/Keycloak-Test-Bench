"""Accès à l'API d'administration de Keycloak, avec le compte « gerante » (mots de passe lus dans donnees/keycloak/)."""
import os
from pathlib import Path

import httpx

RACINE = Path(__file__).resolve().parents[1]
URL = os.environ.get("KEYCLOAK_URL", "http://127.0.0.1:18480")
DOMAINE = "atelier-velo"


def lire_env(chemin):
    lignes = [x.split("=", 1) for x in Path(chemin).read_text().splitlines() if "=" in x and not x.startswith("#")]
    return {k: v for k, v in lignes}


COMPTES = lire_env(RACINE / "donnees/keycloak/comptes.env")


class Admin(httpx.Client):
    """Client HTTP dont les chemins partent de /admin/realms/ ; lève une erreur si Keycloak refuse."""

    def __init__(self, nom="gerante", mot_de_passe=None, url=URL):
        r = httpx.post(f"{url}/realms/master/protocol/openid-connect/token", data={
            "grant_type": "password", "client_id": "admin-cli", "username": nom,
            "password": mot_de_passe or COMPTES["GERANTE_MOT_DE_PASSE"]})
        if r.status_code in (400, 401):
            raise SystemExit(f"Keycloak refuse le compte {nom} : {r.json().get('error_description')}")
        r.raise_for_status()
        super().__init__(base_url=f"{url}/admin/realms/", timeout=30,
                         headers={"Authorization": f"Bearer {r.json()['access_token']}"},
                         event_hooks={"response": [self._controler]})

    @staticmethod
    def _controler(r):
        if r.status_code >= 400:
            r.read()
            raise RuntimeError(f"{r.request.method} {r.request.url.path} : {r.status_code} {r.text[:300]}")

    def client(self, nom, domaine=DOMAINE):
        return next(iter(self.get(f"{domaine}/clients", params={"clientId": nom}).json()), None)

    def portee(self, nom, domaine=DOMAINE):
        return next((x for x in self.get(f"{domaine}/client-scopes").json() if x["name"] == nom), None)

    def compte(self, nom, domaine=DOMAINE):
        return next(iter(self.get(f"{domaine}/users", params={"username": nom, "exact": True}).json()), None)

    def secret(self, nom, domaine=DOMAINE):
        return self.get(f"{domaine}/clients/{self.client(nom, domaine)['id']}/client-secret").json()["value"]
