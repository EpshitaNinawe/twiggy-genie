# Twiggy Genie · local handoff

**Local verification completed on 27 December 2026. Hosting and owner push are pending.** No public deployment, subscription, Git staging, commit or push. The repository was already published by its owner. No change to the official inputs or existing account data was required. Tests created separate synthetic users and isolated test schemas.

## Open or restart

[Website](http://localhost:5173) · [API](http://127.0.0.1:8000) · [Readiness](http://127.0.0.1:8000/ready) · [OpenAPI](http://127.0.0.1:8000/docs) · [MCP](http://127.0.0.1:8000/mcp). MCP requires an authenticated client. Opening that URL as a web page should fail authentication.

Services were left running. After reboot, start PostgreSQL and the API in one PowerShell window from the project root.

```powershell
python scripts/local.py
Set-Location backend
..\.venv\Scripts\alembic.exe upgrade head
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

In a second window from the root run

```powershell
Set-Location frontend
npm.cmd run dev -- --force
```

The current database is seeded. A fresh installation additionally needs the private distribution and the seed step in [README](README.md). Keep the development origin as localhost. Do not run a duplicate server.

## Personal acceptance

1. Register a fictional Pune vegetarian user around dinner with no additional exclusions. Try “kuch meeta and budget 500 rupee” and “kuch meeta aur budget 500 rupee”. The verified run returned Gulab Jamun (Regular) ₹151, Rasmalai ₹151 and Fruit Custard ₹156 in both cases. Expect matching open desserts only, or no match. Expand the route. Each search should have one search_restaurants and no add_to_cart. Check the cart.
2. Try “मुझे पाँच सौ रुपये के अंदर कुछ मीठा चाहिए”, then “kuch meetha under 500”. Strict under uses ₹499. The Hindi run timed out and still gave relevant local results. Change reply language or say “meetha nahi kuch spicy chahiye”. No sweets should remain.
3. Select an eligible result, change quantity, try an unaffordable amount, swap within the kitchen and review. Reject once. Preview again, change the cart, then check that an older approval cannot buy. Confirm the fresh preview. Track and cancel early. Above ₹2,000 you must approve twice.
4. In two browser profiles join a shared group, add, lock and try editing as a guest. Only the host can review. Check saved items, schedule a preview and inspect the orders page. These are simulated deliveries.
5. Follow [the SDK instructions](docs/MCP.md) to verify evaluator isolation. Do not post bearer values in recordings. Try an unavailable or allergen-conflicting item and confirm a refusal.

[Desktop](docs/sweet-1440.png) · [Mobile](docs/sweet-390.png) · [Bug evidence](docs/MANUAL_BUG_ANALYSIS.md) · [Design](docs/DESIGN_SYSTEM.md)

## What changed and what was measured

- Local parsing missed meeta. Gemini found dessert but the old merge deleted it. Both paths used an unrelated ranking pool. A hidden restrict operation changed cart version. Now food.py, language.py, planner.py, catalog.py, schemas.py, mcp_server.py and agent.py carry typed constraints to actual search, validate results and leave search limits on the session. [Classification](docs/DISH_CLASSIFICATION_REPORT.md) covers 3,000 records and 46 base names.
- chat.py, commerce.py, service.py, main.py, db.py and migration 9e227b503ca4 enforce preview references, late limits, group locks and existing transactional safeguards. Same-origin production startup and the official SDK were verified locally. No hosted endpoint or named third-party assistant was tested.
- React components, CSS, typography and tests cover preference chips, provider route, separate metadata, editable voice transcript, meal comparison, shared bill, receipt, favourites and simulated progress. Existing artwork preserved. **DEFERRED — Separate future image improvement task.**
- 103 pytest, nine Vitest and ten compiled-site Edge journeys passed. Alembic upgraded an empty schema, the catalogue seeded twice and schema checks passed. TypeScript, Vite, Ruff, pip check, npm audit and pip-audit passed. No known advisories in the audited dependency sets. Startup, CSP, origin, assets, readiness and missing MCP authorization were verified in local production mode. The SDK smoke tested all eight tools, safety refusal, rejection, approval, replay and cancellation with a temporary profile. The [visual audit](docs/FRONTEND_AUDIT.md) links real captures.
- [Official evaluation](docs/EVALUATION_FAILURE_ANALYSIS.md) measured 33/40, one fallback and zero measured violations. Case 13 recovered separately. Six catalogue conflicts remain failed and were accepted as release exceptions. Mean 1.25 calls and 3,929 ms. Total live cost unknown. A separate local dinner control passed 34/40. [Language](docs/LANGUAGE_EVALUATION.md) passed 80/80, 63 searches and 172 cards, including five no-match cases. The Hindi dessert query used fallback twice.
- [Audit](docs/PROJECT_AUDIT.md), [acceptance](LOCAL_ACCEPTANCE_CHECKLIST.md) and [submission](SUBMISSION_CHECKLIST.md) distinguish verified and outstanding work. Docker unavailable. CI workflow parsed but remote status unverified. Voice hardware, accessibility on real devices, provider reliability, unsupported ingredients and free hosting limits remain open. Admin access was tested with fixtures only.
- [Personal actions and exact Git commands](MANUAL_ACTIONS.md) · [walkthrough](docs/WALKTHROUGH.md) · [demo](docs/DEMO_SCRIPT.md) · [deployment gate](docs/DEPLOYMENT_CHECKLIST.md). Release authorization is conditional. The remaining external steps are listed in MANUAL_ACTIONS.md.
