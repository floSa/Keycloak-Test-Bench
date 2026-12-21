"""Client MCP : ouvre le navigateur pour la connexion, puis utilise les deux outils."""
import asyncio

import httpx2
from mcp import Client
from mcp.client.oauth import BrowserAuth, OAuthError, RegisteredClient, ServerSettings
from mcp.client.streamable_http import streamable_http_client

ADRESSE = "http://127.0.0.1:18503/mcp"
CLIENT = RegisteredClient(issuer="http://127.0.0.1:18480/realms/atelier-velo", client_id="client-outils")


async def main():
    # adresse de retour fixe : le kit MCP ne l'accepte que pour un serveur de confiance, désigné explicitement
    reglages = ServerSettings(client=CLIENT, redirect_uri="http://127.0.0.1:18504/callback",
                              allow_fixed_redirect_uri=True)
    connexion = BrowserAuth("Client de l'atelier", server_settings={ADRESSE: reglages})
    async with httpx2.AsyncClient(auth=connexion) as http:
        async with Client(streamable_http_client(ADRESSE, http_client=http)) as client:
            for outil, arguments in (("lire_stock", {"piece": "pneu"}),
                                     ("modifier_stock", {"piece": "pneu", "quantite": 11})):
                r = await client.call_tool(outil, arguments)
                print(outil, "→ REFUSÉ :" if r.is_error else "→", r.content[0].text)


try:
    asyncio.run(main())
except* OAuthError as groupe:
    print("connexion refusée :", groupe.exceptions[0])
