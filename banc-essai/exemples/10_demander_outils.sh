#!/usr/bin/env bash
# Demande la liste des outils au serveur MCP, sans jeton, et affiche la réponse avec ses en-têtes.
curl -si http://127.0.0.1:18503/mcp \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2026-07-28' -H 'Mcp-Method: tools/list' \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {"_meta": {
       "io.modelcontextprotocol/protocolVersion": "2026-07-28",
       "io.modelcontextprotocol/clientInfo": {"name": "essai", "version": "1"},
       "io.modelcontextprotocol/clientCapabilities": {}}}}'
