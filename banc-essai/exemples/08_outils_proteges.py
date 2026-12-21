"""Le même serveur d'outils, protégé selon l'autorisation MCP du 28 juillet 2026."""
import jwt
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from agent import STOCK

ADRESSE = "http://127.0.0.1:18503/mcp"
EMETTEUR = "http://127.0.0.1:18480/realms/atelier-velo"
CLES = jwt.PyJWKClient(f"{EMETTEUR}/protocol/openid-connect/certs")


class Verificateur:
    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            j = jwt.decode(token, CLES.get_signing_key_from_jwt(token), algorithms=["RS256"], issuer=EMETTEUR,
                           audience=ADRESSE, options={"require": ["exp", "iss", "aud", "sub"]})
        except jwt.PyJWTError:
            return None
        return AccessToken(token=token, client_id=j["azp"], scopes=j["scope"].split(), expires_at=j["exp"],
                           resource=ADRESSE, subject=j["sub"], claims=j)


serveur = MCPServer("outils-atelier", token_verifier=Verificateur(), auth=AuthSettings(
    issuer_url=EMETTEUR, resource_server_url=ADRESSE, required_scopes=["outils:lire"],
    scopes_supported=["outils:lire", "outils:modifier"], validate_token_resource=True))


@serveur.tool()
def lire_stock(piece: str) -> str:
    """Donne la quantité en stock d'une pièce : pneu, chaîne ou selle."""
    return f"{piece} : {STOCK[piece]} en stock"


@serveur.tool()
def modifier_stock(piece: str, quantite: int) -> str:
    """Remplace la quantité en stock d'une pièce."""
    if "outils:modifier" not in get_access_token().scopes:
        raise ToolError("permission « outils:modifier » exigée")
    STOCK[piece] = quantite
    return f"{piece} : {quantite} en stock"


if __name__ == "__main__":
    serveur.run("streamable-http", host="127.0.0.1", port=18503)
