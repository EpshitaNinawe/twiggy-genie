# Twiggy Genie

Order simulated food in six Indian cities through a chat-first React website or a compatible MCP assistant. The service searches the official catalogue, checks each dish against the diner’s restrictions, maintains an isolated cart and requires a fresh preview before purchase. No real deliveries, payments or restaurant transactions occur.

![Welcome screen captured in Edge](docs/welcome.png)
![Genie conversation with a simulated test identity](docs/chat.png)

[Desktop conversation](docs/sweet-1440.png) · [Mobile conversation](docs/sweet-390.png) · [Local acceptance and release gate](LOCAL_ACCEPTANCE_CHECKLIST.md) · [Local evidence](LOCAL_REPORT.md) · [Release report](docs/RELEASE.md)

## Public demo

[Open Twiggy Genie](https://twiggy-genie-czdp.onrender.com) · [Backend health](https://twiggy-genie-czdp.onrender.com/health) · [Catalogue readiness](https://twiggy-genie-czdp.onrender.com/ready) · [Release evidence](docs/DEPLOYMENT.md)

Use a new fictional account and a unique password. Orders and deliveries are simulated. The free service can take a minute to wake. Browser, API and MCP share the same origin. The remote Streamable HTTP endpoint is `https://twiggy-genie-czdp.onrender.com/mcp`. Obtain a fresh bearer token privately with `POST /api/eval/token` using the [client instructions](docs/MCP.md).

## Competition task and feature status

The challenge is to let diners order through a web app or an external AI assistant using the same authenticated commerce operations. Both interfaces must respect the official menu, each user's restrictions and their explicit approval before creating a simulated order.

|Category|Evidence and limits|
|---|---|
|Mandatory|Registration, login, isolated evaluator tokens, restaurant search, menus, cart, preview, confirmation, simulated ordering, tracking and cancellation passed through the tested interfaces. The official SDK exercised all eight tools.|
|Good to have|Streaming replies, visible tool calls, live cart updates, preference memory and live order tracking were exercised in the browser or backend tests.|
|Bonus|English, Hindi and Hinglish prompts, group invites, shared checkout and time-based ranking were tested. Speech events were simulated. Hardware voice remains unverified. Optional weather is disabled on the hosted service.|
|Additional|Saved chats, favourites, repeat orders, scheduled previews and authenticated cart sharing were tested. Meal suggestions infer courses. Conflict explanations and comparisons have limited coverage. Dashboard layout used fixtures.|

The [submission checklist](SUBMISSION_CHECKLIST.md) and [feature matrix](docs/FEATURE_STATUS.md) distinguish public checks from local tests and partial features.

The recorded Gemini acceptance run succeeded on **33 of 40 tasks (82.5%)** with zero measured constraint violations, 1.25 tool calls per case and 3.929 seconds mean latency. Full-run cost is unknown. Case 13 passed on a separate retry. Cases 5, 6, 15, 20, 29 and 34 remain failed and were accepted by the project owner as release exceptions. No grader changes were made.

## Local status

|Area|Evidence|
|---|---|
|PostgreSQL and catalogue|17.12, Alembic upgrade and consistency check, two verified imports of 120 restaurants and 3,000 dishes|
|Backend|104 pytest tests passed including real MCP transport, concurrent placement, restrictions, group isolation and scheduled previews|
|Frontend|TypeScript and Vite build passed. Nine component tests and ten Playwright Edge journeys passed, including two independent browser sessions sharing a cart|
|Gemini|Real native function calling verified. Initial wall-clock 22/40. Latest controlled run 33/40, one separate successful timeout retry. Six documented catalogue conflicts remain failed|
|Delivery|[Verify passed](https://github.com/EpshitaNinawe/twiggy-genie/actions/runs/52059042506) on 6a3a745. 10/10 public Edge journeys passed. Free Render Docker service and persistent Neon PostgreSQL|

Read [feature status and submission checks](docs/FEATURE_STATUS.md) before presenting. Illustrative AI-generated food images are separate from source menu facts.

## Quick start on this Windows workstation
If the services are already running, open [Twiggy Genie](http://localhost:5173), choose **Meet Genie** and register with a simulated address and an unused email such as a unique alias at example.com. Choose your own test password of at least 10 characters. Sign out and sign back in with those details. There is no shared default password. Use Mumbai for a late-night demonstration until 02:00 IST. Between 02:00 and 10:00 all official schedules are closed. Try “Show vegetarian food under ₹400”, “add first”, “make it two”, “preview”, then “reject” or “confirm”. Adjust to current availability. A profile cap can block quantity increases.

After a reboot start the local database once from root. Do not run initdb on an existing cluster.
```powershell
python scripts/local.py
```
First terminal from root
```powershell
Set-Location backend
..\.venv\Scripts\alembic.exe upgrade head
..\.venv\Scripts\python.exe -m app.seed
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```
Second terminal from root
```powershell
Set-Location frontend
npm.cmd run dev
```
Open the Vite URL with localhost, not an alternative IP, so the configured origin matches. Check [catalogue readiness](http://127.0.0.1:8000/ready) and [API docs](http://127.0.0.1:8000/docs). Stop foreground services with Ctrl+C. Stop the optional project-local cluster with `& .\.local\node_modules\@embedded-postgres\windows-x64\native\bin\pg_ctl.exe -D .local\cluster stop` from root.

## Reproduce on another machine
Use Python 3.13, Node 22.12+ and PostgreSQL 17. The tested versions include Python 3.13.1, Node 22.13.1, FastAPI 0.168.5, SQLAlchemy 2.0.59, Alembic 1.20.1, Pydantic 2.14.4, psycopg 3.3.11, MCP 1.30.0, google-genai 3.12.0, React 19.3.1, Vite 7.3.8, TypeScript 5.9.3 and Tailwind 4.3.5. See [backend pins](backend/requirements.txt) and [npm lock](frontend/package-lock.json). See [Vite prerequisites](https://vite.dev/guide/).

Obtain the authorized organizer distribution privately. Follow [data instructions](data/README.md). The public repository cannot recreate those inputs. Do not create a fake replacement catalogue.

Windows installation, from the project root
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
npm.cmd ci --prefix frontend
npm.cmd install --prefix .local --ignore-scripts --no-audit @embedded-postgres/windows-x64@17.12.0-beta.19
python scripts/local.py
```
The optional Windows builder creates a private .env and loopback-only cluster on 55432. It uses a third-party packaged PostgreSQL binary for development. For an existing PostgreSQL installation skip both Windows cluster commands and use the general steps below.

Linux/macOS or an existing database
```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
npm ci --prefix frontend
python scripts/configure.py
createdb twiggy
# Set DATABASE_URL privately in .env for the actual local PostgreSQL role and twiggy database.
cd backend
alembic upgrade head
python -m app.seed
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
# From a second terminal in frontend
npm run dev
```
For Docker Compose generate the private .env once if needed, then run `docker compose up --build -d` from root. Stop local processes using ports 5173 and 8000 first. The one-off seed container reads data/raw in read-only mode. See [deployment](docs/DEPLOYMENT.md) for details.

## Configuration
The root [environment template](.env.example) lists the service settings. The only browser setting is the optional public API origin in frontend/.env.example. Leave it blank for the included proxy.

* DATABASE_URL uses postgresql+psycopg. POSTGRES_PASSWORD configures the local cluster and Compose. Browser and MCP tokens are generated using secrets. No static signing key is required.
* FRONTEND_URL defaults to http://localhost:5173. MCP_SERVER_URL points at the trusted internal http://127.0.0.1:8000/mcp. ENVIRONMENT=production requires HTTPS for the website.
* Keep GEMINI_API_KEY server-side in the ignored local file or host environment. Use [AI Studio](https://aistudio.google.com/apikey) as described in [external services](docs/EXTERNAL_SERVICES.md). GEMINI_MODEL defaults in the template to gemini-3.1-flash-lite. Restart the API. Run `python check_gemini.py` from backend to make a real test request. Without a working key, local rules and ordinary browsing remain available.
* WEATHER_ENABLED=true opts into Open-Meteo. CONFIRMATION_TTL_SECONDS defaults to 300 and ORDER_SIMULATOR_INTERVAL_SECONDS to 45. Optionally set INPUT_USD_PER_MILLION and OUTPUT_USD_PER_MILLION for estimated model pricing. No billing setup is required by the app.

## Ask for food in English, हिंदी or Hinglish

**Chat history** is beside New chat. On the narrowest phones use the clock-arrow icon. Completed conversations are saved to your account in PostgreSQL. Reloading or revisiting Genie restores the current thread. After signing in again, use History to find a title and resume. New chat keeps earlier conversations. To permanently remove one, select its trash icon and confirm. This leaves the cart and orders alone.

Saved recommendations and receipt notes are historical. Ask for a new preview to order. Avoid entering secrets or private addresses in messages. This feature starts with migration `34d1bd719aac` and cannot reconstruct messages that were never stored. Run `alembic upgrade head` before launching an updated backend on an existing installation.

Try “kuch meeta aur budget 500 rupee” in Pune. Genie extracts required tags and price before searching, checks each dish's official diet and allergen fields, and scores only eligible matches. Strict “under 500” means at most ₹499. Profile limits and saved conversation limits apply to later edits. A recommendation alone never calls add_to_cart. New chat clears conversation state. A basket already carrying tighter rules retains them until emptied. See [why the original search failed](docs/MANUAL_BUG_ANALYSIS.md).

The app includes open restaurants, voice controls, memory and quick searches. Group hosts can freeze edits. Schedules prepare reviews only. Existing artwork is illustrative. Further image work is deferred. If a dev module appears stale restart Vite with `npm.cmd run dev -- --force`. If the model times out, check the expandable route and try local search. If a kitchen is closed, use a live available menu or wait until the displayed opening.

## Commerce and MCP
The React client uses JSON HTTP, streamed chat and SSE. Genie calls a real MCP client, which authenticates with the same server used by external hosts. Both adapters call one commerce dispatcher. See [architecture and ER diagrams](ARCHITECTURE.md), [API](docs/API.md), [database](docs/DATABASE.md), [agent](docs/AGENT.md) and [security](docs/SECURITY.md).

## Connect an external AI assistant

|Public service|Address|
|---|---|
|Website and backend base|[https://twiggy-genie-czdp.onrender.com](https://twiggy-genie-czdp.onrender.com)|
|Backend health and catalogue|[GET /health](https://twiggy-genie-czdp.onrender.com/health) and [GET /ready](https://twiggy-genie-czdp.onrender.com/ready)|
|Streamable HTTP MCP|`https://twiggy-genie-czdp.onrender.com/mcp`|
|Fresh test identity|`POST https://twiggy-genie-czdp.onrender.com/api/eval/token`|

Use the exact `/mcp` path without a trailing slash. Send `Authorization: Bearer <token>` on initialization, discovery and every tool request. Opening that URL in a browser without a token returns HTTP 401. If Render has been idle, open readiness and wait for counts of 120 and 3000 before connecting.

### Generate a test token in PowerShell

1. Open PowerShell on a trusted computer. No repository checkout, provider key or paid account is needed for this request.
2. Run the block below. It creates an isolated evaluator and checks the token without displaying it. Supported diets are `veg`, `jain`, `eggetarian` and `nonveg`.

```powershell
$origin = 'https://twiggy-genie-czdp.onrender.com'
$body = @{
    diet = 'veg'
    allergens = @('peanuts')
    city = 'Pune'
    budget = 500
} | ConvertTo-Json
$auth = Invoke-RestMethod -Method Post -Uri "$origin/api/eval/token" -ContentType 'application/json' -Body $body -ErrorAction Stop
if (-not $auth.token) { throw 'No token received.' }
$headers = @{ Authorization = "Bearer $($auth.token)" }
$me = Invoke-RestMethod -Method Get -Uri "$origin/api/me" -Headers $headers -ErrorAction Stop
$me.profile | Select-Object city, diet, budget
```

3. Expect Pune, veg and 500. Keep this window open for the connection steps. The raw token is in `$auth.token` and expires in one hour. Every call to the token endpoint creates a new user with a separate cart. To use your existing website cart, sign in and select **Preferences → Create access token** instead.
4. Use only the chosen client's private credential field or a session variable. Never paste a token into chat, a URL, source code or shared settings. Anyone holding it can act as that user. Reconnect with a fresh credential after expiry. For local development replace the origin in both requests and the MCP configuration with `http://127.0.0.1:8000`.

### Client compatibility and setup

These instructions reflect vendor documentation reviewed on 27 December 2026. The public server was verified with the official Python MCP SDK and Inspector. No signed-in connection to the four clients below was tested.

**Claude website — documented Bearer option**

1. In [Claude](https://claude.ai/) open **Connectors → + Add → Add custom connector**. Enter `https://twiggy-genie-czdp.onrender.com/mcp` and continue.
2. Choose **API key** as the sign-in method and **Authorization: Bearer** under **Send as**. Supply just the raw token. Claude adds the prefix. If clipboard history and sync are off on your trusted machine, run `Set-Clipboard -Value $auth.token`, paste into the private field and clear the clipboard with `Set-Clipboard -Value ' '`. This is a Twiggy token. Keep all provider and hosting keys private.
3. Choose **Add**. In a new chat open **+ → Connectors**, enable Twiggy Genie and try the read-only prompt below. If the client offers only OAuth, stop and check plan and workspace controls. Avoid sharing an individual credential across an organization.

[Anthropic's remote connector guide](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp) lists one custom connector on Free. Managed workspaces require owner or authorized administrator setup. [Supported regions](https://www.anthropic.com/legal/supported-regions) include India.

**Cursor desktop — documented HTTP headers**

1. Fully exit Cursor. In the PowerShell window above run `$env:TWIGGY_MCP_TOKEN = $auth.token`, then launch the editor from that window with `cursor .` if the CLI is installed. Start in a trusted folder. An already-running process may retain its previous environment.
2. Merge this entry into the existing personal `$HOME\.cursor\mcp.json`. Keep the placeholder literal. Avoid project or shared team configuration for an individual credential.

```json
{
  "mcpServers": {
    "twiggy-genie": {
      "url": "https://twiggy-genie-czdp.onrender.com/mcp",
      "headers": {
        "Authorization": "Bearer ${env:TWIGGY_MCP_TOKEN}"
      }
    }
  }
}
```

3. Reload the MCP entry in the editor’s MCP settings or restart it from the same shell. Inspect the tool list and try the read-only prompt. For a 401, check the token's age, environment inheritance and correct header interpolation. Fully quit and relaunch after changing the token. When finished, close the editor and run `Remove-Item Env:TWIGGY_MCP_TOKEN -ErrorAction SilentlyContinue`.

The [editor MCP guide](https://docs.grok.com/build/agents-window/mcp) documents the Cursor-compatible JSON format, environment substitution, local versus cloud configuration and enterprise allowlists. Free usage and [available models](https://docs.grok.com/build/agents-window/help/models-and-usage/available-models) are limited. No specific editor plan was tested.

**ChatGPT website — OAuth setup needed**

[ChatGPT's connection guide](https://developers.openai.com/api/docs/guides/custom-mcp-server) lists OAuth, unauthenticated and mixed modes. It provides no documented fixed Bearer field for this protected endpoint. Twiggy requires authentication even during initialization. A compatible [OAuth integration](https://developers.openai.com/plugins/build/auth) with discovery and user authorization is required first. The evaluator endpoint does not implement OAuth.

After that integration exists, authorized users can open **Plugins → + → Add custom MCP server**, enter the public MCP URL, select OAuth, authorize and inspect the tools. A legacy interface may show **Apps → Create**. Keep write approvals enabled. [OpenAI's workspace guide](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt) documents full support on Business and Enterprise/Edu subject to permissions. Do not assume a personal plan enables full checkout.

**Gemini website — region and OAuth restrictions**

[Google’s custom apps guide](https://support.google.com/gemini/answer/17209137) requires a personal Google account, age 18+, US location, English and History enabled. Users in India and work or school accounts are outside the documented rollout. The Gemini API used inside Twiggy is separate from this website feature.

Google documents [OAuth client registration](https://developers.google.com/connected-apps/mcp/dev-mode/usage) and no arbitrary Bearer field. After adding compatible OAuth support, an eligible user can open **Settings → Connected Apps → Custom apps**, enter the public MCP URL, complete sign-in and select the app with `@`. Advanced credentials refer to OAuth client registration. Do not enter an evaluator token there.

### Verify the connection safely

Ask the client to **use Twiggy Genie to call view_cart, then search_restaurants for vegetarian food in Pune within ₹500. Do not modify the cart or place an order.** Check that it actually called the tools. A valid empty result is possible outside restaurant hours. For a client-independent test use the [SDK and Inspector instructions](docs/MCP.md).

When finished, clear this PowerShell session's variables with `Remove-Variable auth,headers,me -ErrorAction SilentlyContinue`. This does not revoke an issued token. Remove saved credentials from the client when done. Only authorize a simulated purchase after checking the actual preview. Never bypass authentication, disable origin checks or enable automatic approval of order tools.

The eight tools are `search_restaurants`, `get_menu`, `add_to_cart`, `view_cart`, `preview_order`, `place_order`, `track_order` and `cancel_order`. Always show the preview. Over ₹2,000, require a second decision and the server-issued challenge. The external host is responsible for genuine human approval.

## Test and evaluate
Use an activated virtual environment or replace python and ruff with their .venv executable paths. The test role must be allowed to create a local test database. No production resets.
```powershell
Set-Location backend
ruff check app tests
python -m pytest -q
python smoke.py
Set-Location ../frontend
npm.cmd test
npm.cmd run build
npm.cmd run e2e
Set-Location ..
python evals/local.py --limit 25 --output .local/recheck
```
The browser and smoke tests require running services. For paid or quota-limited model use only run the next command after checking the project’s plan. From root run `python evals/local.py --live --output .local/live`. Optional --dinner fixes catalogue time in a private test schema. [Testing](docs/TESTING.md) and [evaluation methodology](evals/README.md) include individual checks and grading limitations.

|Run|Passed|Detected violations|Mean MCP calls|Mean latency|Estimated text cost USD|
|---|---:|---:|---:|---:|---:|
|[Local rules, wall clock](evals/results/baseline/intents-local.md)|25/40|0|1.275|532 ms|Unknown|
|[Gemini, after midnight](evals/results/intents-gemini.md)|22/40|0|1.225|1,962 ms|0.00827425|
|[Gemini, initial controlled 19:00](evals/results/intents-gemini-dinner.md)|22/40|0|1.675|2,408 ms|0.00828775|
|[Gemini, corrected controlled 19:00](evals/results/regression/intents-gemini-dinner.md)|31/40|0|2.425|1,998 ms|Unknown|
|[Local rules, controlled 19:00](evals/results/regression/intents-local-dinner.md)|34/40|0|2.300|381 ms|Unknown|
|[Local, actual time](evals/results/review/intents-local.md)|34/40|0|1.35|396 ms|0|
|[Local, dinner](evals/results/review/intents-local-dinner.md)|34/40|0|1.35|390 ms|0|
|[Gemini, review dinner](evals/results/review/intents-gemini-dinner.md)|24/40|0|1.35|4,189 ms|Unknown|
|[Gemini, compact dinner](evals/results/compact/intents-gemini-dinner.md)|29/40|0|1.375|5,046 ms|Unknown|
|[Gemini, acceptance dinner](evals/results/acceptance/intents-gemini-dinner.md)|33/40|0|1.25|3,929 ms|Unknown|
|[Gemini, retry 13 only](evals/results/acceptance/retry/intents-gemini-dinner.md)|1/1|0|1|7,021 ms|0.0002275 paid equivalent|
|[Local, acceptance dinner](evals/results/acceptance/intents-local-dinner.md)|34/40|0|1.35|1,115 ms|0 model calls|

After building, run `python ../evals/local.py --dinner --browser` from backend with the virtual environment active. This mode creates a temporary local schema, applies migrations, seeds twice and runs Edge against the compiled frontend without Gemini. See [visual audit](docs/FRONTEND_AUDIT.md) and [operator steps](MANUAL_ACTIONS.md).

[Failure analysis](docs/EVALUATION_FAILURE_ANALYSIS.md) · [80 language checks](docs/LANGUAGE_EVALUATION.md) · [Demo script](docs/DEMO_SCRIPT.md)

The earlier controlled regression had 39 verified Gemini first turns and a 504 fallback counted as a failure. Cost is unknown for that run. No measured violation is a limited observation. Cases with no available match, imperfect intent parsing or incompatible expectations still fail. The 40 cases are samples, not official hidden tests. [Detailed results](evals/results/regression/intents-gemini-dinner.json) include individual failures. An additional three synthetic cases scored 2/3 under real late-night hours.

## Project map
```text
backend/
  app/ auth, db, schemas, seed, catalog, commerce, service, main, worker
       mcp_server, client, language, planner, food, agent, comparison, chat, conversations
  migrations/ env.py, script.py.mako, versions/
  tests/ conftest, browser_server, test_contract, test_features, test_safety, test_history, test_extra, test_cravings
  check_gemini.py, report.py, smoke.py, requirements.txt, alembic.ini, pyproject.toml, Dockerfile
frontend/
  src/ main.tsx, Welcome.tsx, Chat.tsx, History.tsx, Pages.tsx, common.tsx, Dashboard.tsx
       api.ts, style.css, ui.test.tsx
  public/food.png, tests/{audit,buyer,cravings,group,history}.spec.ts, vite.config.ts, playwright.config.ts
  index.html, package.json, package-lock.json, tsconfig.json, .npmrc, .env.example, nginx.conf, Dockerfile
data/ README.md, raw/ (private), fixtures/edge.json
evals/ local.py, language.py, run.py, results/, README.md
scripts/ configure.py, local.py, scan.py, scan_history.py
docs/ technical guides, screenshots, evidence, Git and walkthrough resources
learning-notes/ private study chapters (ignored)
.github/workflows/ci.yml
.env.example, .gitignore, .dockerignore, docker-compose.yml, render.yaml
AGENTS.md, ARCHITECTURE.md, DEVELOPMENT_PROGRESS.md, README.md
```

[Development record](DEVELOPMENT_PROGRESS.md) · [AI contributions](docs/AI_USAGE_LOG.md) · [Walkthrough and 102 questions](docs/WALKTHROUGH.md) · [Manual GitHub setup](docs/GITHUB_SETUP.md) · [Commit plan](docs/COMMIT_PLAN.md) · [Deployment instructions](docs/DEPLOYMENT.md)

## Three-line submission summary
Twiggy Genie helps diners find meals that fit their budget and dietary needs, then place simulated orders in English, Hindi or Hinglish.<br>
I used React, FastAPI, PostgreSQL and Gemini with eight authenticated MCP tools, allergen checks and explicit checkout approval.<br>
Next, I’d help groups resolve conflicting preferences by showing which constraints rule out each meal and suggesting alternatives.
