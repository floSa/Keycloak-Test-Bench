"""La même API : jeton de Keycloak vérifié à chaque requête, rôle exigé."""
from typing import Annotated

import jwt
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from agent import repondre

EMETTEUR = "http://127.0.0.1:18480/realms/atelier-velo"
CLES = jwt.PyJWKClient(f"{EMETTEUR}/protocol/openid-connect/certs")  # clés publiques, gardées en mémoire

app = FastAPI()


def verifier(entete: Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())]) -> dict:
    """Refuse (401) un jeton faux, expiré, d'un autre émetteur ou destiné à une autre application."""
    try:
        return jwt.decode(
            entete.credentials,
            CLES.get_signing_key_from_jwt(entete.credentials),
            algorithms=["RS256"],
            issuer=EMETTEUR,
            audience="api-assistant",
            options={"require": ["exp", "iss", "aud", "sub"]},
        )
    except jwt.PyJWKClientConnectionError:
        raise HTTPException(503, "Keycloak injoignable")
    except jwt.PyJWTError as e:
        raise HTTPException(401, f"jeton refusé : {e}", {"WWW-Authenticate": "Bearer"})


def exiger(role: str):
    """Refuse (403) une personne connue qui n'a pas le rôle."""
    def controle(jeton: Annotated[dict, Depends(verifier)]) -> dict:
        if role not in jeton.get("realm_access", {}).get("roles", []):
            raise HTTPException(403, f"rôle « {role} » exigé")
        return jeton
    return controle


class Question(BaseModel):
    question: str


@app.post("/question")
def question(q: Question, jeton: Annotated[dict, Depends(exiger("utilisateur-assistant"))]):
    return {"reponse": repondre(q.question), "pour": jeton["preferred_username"]}
