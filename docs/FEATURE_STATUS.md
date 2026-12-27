# Requirements traceability and submission audit

Evidence from the local Windows workspace, 26 December 2026 IST. Tests are under backend/tests unless noted. A verification applies to the cited paths, not every possible input. V = implemented and exercised, U = implemented but unverified in the target environment, P = partial, B = external dependency, M = manual, N = absent.

|Requirement|Implementation|Evidence and result|State and limitations|
|---|---|---|---|
|§1–3 scope and process|README, DEVELOPMENT_PROGRESS, docs|Working local app, real PostgreSQL and agent|V, competition score unknown|
|§4–6 stack and design|requirements.txt, package-lock, ARCHITECTURE|pip check, tsc, Vite build passed|V, SDK 1.x deliberately pinned|
|§7 private Git preparation|ignore files, scripts/scan.py, GITHUB_SETUP|Local pattern scan passed|M, inspect staged files before public push|
|§8 dataset|seed.py, DATASET_ANALYSIS|CSV parity and two seed runs 120/3000|V, private data needed for reproduction|
|§9 migrations|db.py, migrations|upgrade and alembic check passed|V, future timestamp widening needed|
|§10 identity|auth.py, main.py|test_auth, test_traps, Playwright passed|V, one-hour bearer, no password reset|
|§11 evaluator|main.evaluator|user fixture, smoke, 40 real cases|V, no signup or required address|
|§12–13 discovery, menu, ETA|catalog.py|test_geo, test_tools, test_conflict_and_meal|V, approximate distances and time|
|§14 cart|commerce.edit, basket|test_high_and_edits, test_parallel_group|V, one restaurant, version optional for simple adds|
|§15 purchase and tracking|advance, worker, events|test_schedule_and_simulate, test_tools, buyer.spec|V, reconnect after sustained network outage unverified|
|§16 MCP|mcp_server.py, client.py|test_tools and smoke.py passed with official SDK|V locally. Public URL B. OAuth N|
|§17 high approval and replay|verify, place|test_race, test_chat_approval, test_revalidate|V, host still responsible for consent|
|§18 Genie and multi-turn|agent.py, planner.py|test_chat passed, 40 wall-clock Gemini cases and two dinner runs|P, general language and ambiguous requests still fail|
|§19 guardrails|catalog.conflict, commerce, agent|test_traps, test_cross_channel_limits, test_tools|V for tested inputs. Free-form messages can be misunderstood|
|§20 streaming and traces|chat.py, comparison.py, Chat.tsx|Playwright trace and live comparison SDK probe passed|P, checks each streamed comparison sentence. Ordinary replies are rendered from tool data|
|§21 memory and repeat|memories, service, agent|test_schedule_and_simulate passed|P, recent 30 for assistant and approximate Friday resolution|
|§22 SSE|events, Shell|test_sse_access, Playwright|V for subscription/access and browser refresh. Full outage recovery U|
|§23 voice|Chat.tsx|unsupported browser fallback passed|P, physical speech input/output and Hindi recognition need manual tests|
|§23 Hinglish|planner.local, agent|test_language, test_chat, test_chat_approval passed|P, limited phrases and imperfect model interpretation|
|§23 group ordering|groups, commerce, Pages.tsx|test_group, test_parallel_group, test_expired_group|V API and two-browser checkout gating passed in group.spec.ts|
|§23 time and weather|catalog.context|live Open-Meteo returned a condition and outage test passed|V backend, opt in with WEATHER_ENABLED|
|§24 A–D meals, conflict and comparison|bundles, search, comparison, Cards|test_conflict_and_meal, direct stream returned three checked facts|P, inferred courses and partial conflict explanations|
|§24 E cross-client|/api/token and cart|test_auth and SDK tests|V, personal cart only|
|§24 F dashboard|dashboard, Dashboard.tsx, report.py|test_dashboard_access passed|P, operator imports reports, layout tested with a fixture, hosted data import U|
|§24 G–K recovery, repeat, favourites, ranking, audit|agent, catalog, main, service|test_favorite_isolation, memory test and actual searches|P, unavailable recovery and all ranking factors lack dedicated E2E coverage|
|§24 L schedules|worker.tick, Schedule|test_schedule_and_simulate passed|V, in-app notifications only, service must be running|
|Saved chats|conversations.py, History.tsx|test_history and history.spec verified account isolation, search, continuation and deletion|V, only new browser conversations|
|§25 customer experience|frontend/src|9 component tests and 10 browser journeys passed|P, no full accessibility or physical device audit|
|§26–28 tests and evaluation|tests, evals|103 backend tests, 40 official intents, synthetic cases and over 15 independent traps|V execution, failures retained. No official hidden tests available|
|§29–30 deployment and CI|Dockerfiles, Compose, render.yaml, ci.yml|Local components built and tested separately|U, Docker unavailable. Remote CI pending personal push and review|
|§31–34 docs and learning|README, docs, learning-notes|22 private chapters and 102 questions|V files prepared. Student review M|
|§35 services|EXTERNAL_SERVICES, root .env|Gemini, PostgreSQL and keyless weather exercised|B for hosting only|
|§36–38 final readiness|this audit, README, progress|Local regression and screenshots|M, release, hosted incognito checks and submission outstanding|

## Current evidence

The [current audit](PROJECT_AUDIT.md) and [local checklist](../LOCAL_ACCEPTANCE_CHECKLIST.md) supersede older implementation counts. 103 backend tests passed. The latest controlled Gemini run reached 33/40. Case 13 passed on a separate retry. The owner accepted the other six misses as release exceptions. [Visual review](FRONTEND_AUDIT.md) includes keyboard, short viewport and controlled speech events. Further image work is DEFERRED — Separate future image improvement task.

## Before submission
- [x] Local PostgreSQL, migrations, counts and authentication verified.
- [x] Official MCP client and eight tools tested. Reports retain failures and unknown costs.
- [x] Web build, local browser journey and simulated checkout verified.
- [ ] Review residual agent misses, practice walkthrough, audit security and confirm organizer rules.
- [ ] Run containers and remote CI. Verify streaming, signup, simulated orders, MCP and seed counts on the deployed HTTPS origin in an incognito window.
- [ ] Manually push the reviewed changes to the existing public repository and add verified service URLs after release. Submit only after personal review.
