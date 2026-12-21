"""Combien de temps une API déjà en marche tient-elle pendant un arrêt de Keycloak ? Le jeton présenté reste valable.

Usage : uv run python banc-essai/keycloak/essai_arret.py   (environ 6 minutes ; arrête puis redémarre l'instance du manuel)
"""
import subprocess
import time

from commun import RACINE, URL, Admin, Journal, jeton, programme, questionner
from instance import attendre

j = Journal("essai-arret")
secret = Admin().secret("interface-atelier")
with programme(["uvicorn", "04_api_protegee:app", "--port=18502", "--log-level=error"], 18502):
    questionner(jeton("camille", secret=secret)["access_token"])
    cles = time.time()  # l'API vient de télécharger les clés publiques
    time.sleep(90)
    porteur = jeton("camille", secret=secret)["access_token"]
    emis = time.time()
    subprocess.run(["service/compose.sh", "stop", "keycloak"], cwd=RACINE, check=True, capture_output=True)
    try:
        tenu = None
        while time.time() - emis < 270:
            code = questionner(porteur)[0]
            if code != 200:
                tenu = time.time() - cles
                break
            time.sleep(5)
        j(f"Keycloak arrêté 90 s après le téléchargement des clés ; premier refus : HTTP {code}, "
          f"{tenu and round(tenu)} s après ce téléchargement, jeton émis depuis {round(time.time() - emis)} s (validité 300 s)")
        j.verifier("l'API cesse de répondre avant la fin du jeton, quand ses clés gardées en mémoire ont 5 minutes",
                   code == 503 and 290 < tenu < 320)
    finally:
        subprocess.run(["service/compose.sh", "start", "keycloak"], cwd=RACINE, check=True, capture_output=True)
        attendre(URL)
j.fin()
