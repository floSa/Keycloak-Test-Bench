"""Serveur d'outils MCP sans protection : tout agent qui connaît l'adresse lit et modifie le stock."""
from mcp.server.mcpserver import MCPServer

from agent import STOCK

serveur = MCPServer("outils-atelier")


@serveur.tool()
def lire_stock(piece: str) -> str:
    """Donne la quantité en stock d'une pièce : pneu, chaîne ou selle."""
    return f"{piece} : {STOCK[piece]} en stock"


@serveur.tool()
def modifier_stock(piece: str, quantite: int) -> str:
    """Remplace la quantité en stock d'une pièce."""
    STOCK[piece] = quantite
    return f"{piece} : {quantite} en stock"


if __name__ == "__main__":
    serveur.run("streamable-http", host="127.0.0.1", port=18503)
