# Step by step to submission (today, before 11:59 PM IST)

## 1. Install (15 min)
Install Python 3.12, Git and VS Code. Tick "Add Python to PATH". Unzip the project and open the folder in VS Code.

## 2. Get the AI key (5 min)
Go to console.groq.com > API Keys > Create. Copy it. Never put it in GitHub.

## 3. Run on your laptop (15 min)
Open Terminal in VS Code (Windows PowerShell):

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    $env:LLM_API_KEY="paste_key_here"
    python -m pytest
    uvicorn app.main:app

If "activate" is blocked: Set-ExecutionPolicy -Scope Process RemoteSigned
Open http://127.0.0.1:8000, sign up, type "paneer under 300", then "yes".
Restaurants take orders only during their open hours (IST), so test in the daytime.

## 4. GitHub (15 min)
On github.com: New repository > Public > do NOT add a README. Then:

    git init
    git add .
    git commit -m "Twiggy Genie"
    git branch -M main
    git remote add origin https://github.com/YOURNAME/twiggy-genie.git
    git push -u origin main

## 5. Database (10 min)
neon.com > sign up > New project > copy the connection string (starts with postgresql://).

## 6. Deploy (30 min)
render.com > sign in with GitHub > New > Web Service > your repo > Language: Docker > Free.
Environment variables: DATABASE_URL (from Neon), LLM_API_KEY (from Groq). Click Deploy.
First start loads 3,000 dishes, so wait a few minutes. Your live link looks like https://name.onrender.com
The free plan sleeps when idle and the first visit is slow. The brief needs it up until 31 Jan:
add a free monitor (for example uptimerobot.com) that opens your link every 5 minutes.

## 7. Test the live MCP server (15 min)
Get a token with the README curl command (use your live link; in PowerShell write curl.exe).
Run `npx @modelcontextprotocol/inspector` (needs Node.js). Choose Streamable HTTP, URL = live link + /mcp,
add header Authorization: Bearer TOKEN. Call search_restaurants, get_menu, add_to_cart, preview_order, place_order.

## 8. Evals (30 min)
    python evals/run_evals.py https://YOUR-LINK.onrender.com 25
Paste the last line into README.md. Write the real numbers, even if low. Note one failed case and what you changed.
The free AI limit is small, so run one full round and do not waste calls.
If it says the model is busy, set LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai,
LLM_MODEL=gemini-3.1-flash-lite and use a Gemini key from aistudio.google.com.

    git add .
    git commit -m "Add eval results"
    git push

## 9. Submit
GitHub link, live link, and these 3 lines (change them into your own words):
"Genie orders food by text or voice (English/Hinglish) and always confirms before ordering.
FastAPI, Postgres, an MCP server and an LLM agent; allergy, diet, budget and confirmation rules are enforced in code.
Next: saved chat memory, streaming and pushed live tracking."
Links lock after you submit, so test first. Submit by 8 PM.

## Understand the code
- app/db.py: connects to the database.
- app/models.py: the tables.
- app/seed.py: loads the dataset once.
- app/auth.py: passwords and tokens.
- app/schemas.py: the shape of every answer.
- app/commerce.py: all rules (search, ETA, cart, safety, orders). Read this most.
- app/mcp_server.py: the 8 tools.
- app/agent.py: talks to the AI, runs tools, handles "yes".
- app/main.py: web addresses (API).
- frontend/src/App.jsx: the React screens and voice (built into static/).
- app/extras.py: group orders and weather suggestions.

## Walkthrough questions
Q: Why is the confirmation id in code?
A: An AI can be tricked or make mistakes. Code checks the id is real, unused, not expired, mine, and matches my cart.
Q: When does the agent ask, and when does it act?
A: It asks one question if it cannot know what food is wanted. Else it acts and shows a preview I can change.
Q: How do you stop prompt injection?
A: Restaurant descriptions are never sent to the AI. The AI also cannot place orders.
Q: One eval failure?
A: Answer from YOUR evals/results.json: what was asked, what went wrong, what you changed.
Q: How is ETA found?
A: Preparation time + distance (haversine formula) at 25 km/h. Without a location, 5 km is assumed.
Q: How are passwords safe?
A: scrypt with a random salt. Tokens are stored only as hashes.

## 20 minute demo
1. (3 min) Sign up with an allergy. 2. (5) Browse, menu, cart, checkout, track, cancel. 3. (4) Chat in Hinglish and voice. 4. (4) MCP Inspector: place_order with a fake id fails. 5. (4) Show commerce.py, tests and one eval failure.
