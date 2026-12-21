"""Programme sans utilisateur : il obtient un jeton à son propre nom, puis interroge l'API."""
import os

import httpx

DOMAINE = "http://127.0.0.1:18480/realms/atelier-velo"

jeton = httpx.post(f"{DOMAINE}/protocol/openid-connect/token",
                   data={"grant_type": "client_credentials"},
                   auth=("rapport-nocturne", os.environ["RAPPORT_SECRET"]))
jeton.raise_for_status()
print("jeton obtenu, valable", jeton.json()["expires_in"], "secondes")

for piece in ("pneu", "chaîne", "selle"):
    r = httpx.post("http://127.0.0.1:18502/question", json={"question": f"Combien de {piece} ?"},
                   headers={"Authorization": f"Bearer {jeton.json()['access_token']}"})
    print(r.status_code, r.json())
