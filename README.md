# Twiggy Genie

Order simulated food in six Indian cities through a chat-first React website or a compatible MCP assistant. The service searches the official catalogue, checks each dish against the diner’s restrictions, maintains an isolated cart and requires a fresh preview before purchase. No real deliveries, payments or restaurant transactions occur.

![Welcome screen captured in Edge](docs/welcome.png)
![Genie conversation with a simulated test identity](docs/chat.png)

## Local status

|Area|Evidence|
|---|---|
|PostgreSQL and catalogue|17.12, Alembic upgrade and consistency check, two verified imports of 120 restaurants and 3,000 dishes|
|Backend|43 pytest tests passed including real MCP transport, concurrent placement, restrictions, group isolation and scheduled previews|
|Frontend|TypeScript and Vite build passed. Four component tests and three Playwright Edge journeys passed, including two independent browser sessions sharing a cart|
|Gemini|Real native function calling verified. Initial wall-clock 22/40. Final controlled dinner run 31/40 with one provider timeout|
|Delivery|Docker and CI definitions prepared. No public deployment or verified public links|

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
The root .env.example lists all service settings. The only browser setting is the optional public API origin in frontend/.env.example. Leave it blank for the included proxy.

* DATABASE_URL uses postgresql+psycopg. POSTGRES_PASSWORD configures the local cluster and Compose. Browser and MCP tokens are generated using secrets. No static signing key is required.
* FRONTEND_URL defaults to http://localhost:5173. MCP_SERVER_URL points at the trusted internal http://127.0.0.1:8000/mcp. ENVIRONMENT=production requires HTTPS for the website.
* GEMINI_API_KEY stays local. Use [AI Studio](https://aistudio.google.com/apikey) as described in [external services](docs/EXTERNAL_SERVICES.md). GEMINI_MODEL defaults in the template to gemini-3.1-flash-lite. Restart the API. Run `python check_gemini.py` from backend to make a real test request. Without a working key, local rules and ordinary browsing remain available.
* WEATHER_ENABLED=true opts into Open-Meteo. CONFIRMATION_TTL_SECONDS defaults to 300 and ORDER_SIMULATOR_INTERVAL_SECONDS to 45. Optionally set INPUT_USD_PER_MILLION and OUTPUT_USD_PER_MILLION for estimated model pricing. No billing setup is required by the app.

## Commerce and MCP
The React client uses JSON HTTP, streamed chat and SSE. Genie calls a real MCP client, which authenticates with the same server used by external hosts. Both adapters call one commerce dispatcher. See [architecture and ER diagrams](ARCHITECTURE.md), [API](docs/API.md), [database](docs/DATABASE.md), [agent](docs/AGENT.md) and [security](docs/SECURITY.md).

Request an isolated evaluator identity through **POST /api/eval/token**.
```powershell
$body = '{"diet":"veg","allergens":["peanuts"],"city":"Mumbai","budget":500}'
$auth = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/eval/token -ContentType application/json -Body $body
```
Supply the returned token privately in an Authorization Bearer header for Streamable HTTP at **http://127.0.0.1:8000/mcp**. For your existing web cart issue a separate token under Preferences. Use the [MCP guide](docs/MCP.md) for client configuration and exact arguments.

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

The controlled regression had 39 verified Gemini first turns and a 504 fallback counted as a failure. Cost is unknown for that run. No measured violation is a limited observation. Cases with no available match, imperfect intent parsing or incompatible expectations still fail. The 40 cases are samples, not official hidden tests. [Detailed results](evals/results/regression/intents-gemini-dinner.json) include individual failures. An additional three synthetic cases scored 2/3 under real late-night hours.

## Project map
```text
backend/
  app/ auth, db, schemas, seed, catalog, commerce, service, main, worker
       mcp_server, client, planner, agent, comparison, chat
  migrations/ env.py, script.py.mako, versions/
  tests/ conftest, browser_server, test_contract, test_features, test_safety
  check_gemini.py, report.py, smoke.py, requirements.txt, alembic.ini, pyproject.toml, Dockerfile
frontend/
  src/ main.tsx, Welcome.tsx, Chat.tsx, Pages.tsx, common.tsx, Dashboard.tsx
       api.ts, style.css, ui.test.tsx
  public/food.png, tests/{buyer,group}.spec.ts, vite.config.ts, playwright.config.ts
  index.html, package.json, package-lock.json, tsconfig.json, .npmrc, .env.example, nginx.conf, Dockerfile
data/ README.md, raw/ (private), fixtures/edge.json
evals/ local.py, run.py, results/, README.md
scripts/ configure.py, local.py, scan.py
docs/ technical guides, screenshots, evidence, Git and walkthrough resources
learning-notes/ 20 private study chapters (ignored)
.github/workflows/ci.yml
.env.example, .gitignore, .dockerignore, docker-compose.yml, render.yaml
AGENTS.md, ARCHITECTURE.md, DEVELOPMENT_PROGRESS.md, README.md
```

[Development record](DEVELOPMENT_PROGRESS.md) · [AI contributions](docs/AI_USAGE.md) · [Walkthrough and 102 questions](docs/WALKTHROUGH.md) · [Manual GitHub setup](docs/GITHUB_SETUP.md) · [Commit plan](docs/COMMIT_PLAN.md) · [Deployment instructions](docs/DEPLOYMENT.md)

## Three-line submission summary
Twiggy Genie searches the official six-city catalogue through a React app and eight authenticated MCP tools.  
Gemini interprets natural-language requests while shared Python services validate dietary restrictions, budget and explicit checkout.  
PostgreSQL stores simulated orders, shared carts and tracking history, with SDK tests and reproducible evaluation reports.
