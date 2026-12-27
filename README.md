# Twiggy Genie
Food ordering agent (React UI), Commerce API and MCP server. See ARCHITECTURE.md.

## Run
    pip install -r requirements.txt
    export LLM_API_KEY=your_key      # Windows PowerShell: $env:LLM_API_KEY="your_key"
    uvicorn app.main:app --reload    # http://127.0.0.1:8000
    python -m pytest

Settings: `DATABASE_URL` (Postgres; default SQLite), `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL` (default Groq gpt-oss-120b).

## Get a test token
    curl -X POST http://127.0.0.1:8000/api/eval/token -H "Content-Type: application/json" \
      -d '{"diet":"veg","allergens":[],"city":"Bengaluru","budget":500}'

## MCP
Endpoint `/mcp` (Streamable HTTP), header `Authorization: Bearer <token>`.
MCP Inspector: `npx @modelcontextprotocol/inspector`

## Bonus
Voice in and out (Chrome) and Hinglish.

## Eval results
    python evals/run_evals.py http://127.0.0.1:8000 25

_Paste the final summary line here after running._

## Start
Windows: `.\start.ps1` | Linux/macOS: `sh start.sh`. Set `$env:LLM_API_KEY` first; without it the app runs in demo mode (keyword matching, not AI).

## Frontend (React)
Built files are in `static/`, so Python alone runs the app. After changing `frontend/src`:
    cd frontend && npm install && npm run build
Bonuses: voice, Hinglish, group order (share link from the cart), weather/time suggestions.
