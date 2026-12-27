# Architecture
Browser chat -> /api/chat (agent) -> commerce.py -> database
MCP client   -> /mcp (8 tools)    -> commerce.py -> database

One FastAPI service. All rules are in `commerce.py`, so no caller can skip them.

## Decisions
- **Confirmation id in code:** `place_order` needs a random, single-use id from `preview_order`, valid 5 minutes,
  tied to the user and the exact cart. A prompt cannot fake it.
- **Agent cannot order:** the LLM has no `place_order` tool. Code places the order only when the next message is a clear yes.
- **Prompt injection:** restaurant descriptions are never returned by any tool, so the model never reads them.
- **Allergens and diet:** checked when adding, viewing, previewing and placing.
- **Money:** above 2000 the agent asks twice; MCP needs `accept_warnings`. Over profile budget also warns.
- **Order simulator:** status is calculated from the time since the order was placed (30 s per step).
- **Auth:** scrypt password hashes; only SHA-256 hashes of tokens are stored.

## Ask or act
The model asks one question only when it cannot tell what food is wanted; otherwise it acts, and the preview lets the user correct it.

## Limits / next
Chat history is in memory (one server). Tracking uses polling. No token streaming or token expiry.
The "under N" limit is read with a simple pattern.
