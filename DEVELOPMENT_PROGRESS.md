# Development log · 26 December 2026 IST

|Milestone|Observed evidence|What changed|Suggested commit|
|---|---|---|---|
|Intake|Read six files and checked both representations|Ignore rules, schema design and injection inventory|chore: protect organizer data and record requirements|
|Persistence|PostgreSQL 17.12, migration and Alembic check succeeded. Two imports returned 120 and 3000|Installed local binaries because Docker was absent. Generated private database password.|feat: validate official records and migrate commerce tables|
|Access and commerce|24 tests passed in first contract suite|Argon2, isolated sessions, atomic cart and single-use checkouts|feat: enforce profile and checkout constraints under row locks|
|MCP and Genie|Python client initialized and discovered eight schemas. Gemini returned search with strict limit 349.|Bounded plan, MCP transport and human approval|feat: connect remote tools to a constrained Gemini planner|
|Website|TypeScript and production build passed. Initial component run 3/4. Initial browser test hit ambiguous locator after rejection. Rerun 4/4 and 1/1.|Guard optional scroll method and await dialog closure.|feat: build responsive food assistant and checkout|
|Evaluation|Local baseline 25/40. Live wall-clock 22/40. 0 detected safety violations.|Added explicit alternatives, word-boundary allergen matching after Hinglish test failure and multi-channel cart limits. Expanded 37-test suite passed.|test: measure real agent paths and preserve failures|

Final local audit completed. See below. Private Gemini configuration verified. No external hosting account linked. No Git initialization, submission, billing or public release. Docker, remote CI, public HTTPS, external client compatibility and physical speech hardware need separate verification.

## Final local evidence

* The first controlled evening run reached 22/40. The branch number in a named restaurant request became quantity seven. Excluded branch numbers and added test_branch_number_is_not_quantity. A vague request missed clarification in case 4. Tightened the planner boundary and confirmed the subsequent pass.
* Final isolated 19:00 IST regression reached 31/40 with Gemini, 39 verified first turns and one 504 fallback. Calls averaged 2.425 and p95 was 3893 ms. Cost unknown for this run. Local control reached 34/40. Zero detected violations under the documented checks. Synthetic late-night cases passed 2/3. Reports preserved under evals/results.
* Code changes after the evaluation added explicit next-opening feedback, safer handling of a question mark after confirm, and comparison streaming. A direct comparison SDK check returned three matching sentences and 120 tokens after correcting the stream configuration. These changes received targeted checks. The published aggregate metrics correspond to the recorded runs.
* Final pytest 43 passed, Ruff clean, pip check clean, TypeScript and production build passed, Vitest 4 passed, Playwright Edge 3 passed. Live city-centroid weather returned a condition. YAML syntax parsed for Compose, Render and CI. Local source-pattern scan passed. 20 study chapters and 102 questions verified. Exact local password and Gemini key comparison returned no matches in the candidate source, study notes or frontend build. API and website returned HTTP 200, SDK smoke and migration comparison passed after restart.
* Suggested commit after personal review: fix: tighten request interpretation and verify streamed checkout paths.
* Remaining work requires personal review, physical device testing, Docker, authorized hosting and manual GitHub publication. The current developer services use PostgreSQL on port 55432, API on 8000 and Vite on 5173. No billing enabled, no public service, no submission.

## 26 December · 20:07 IST · resumption checkpoint

- Phase 1 recovery completed. The local API (24740) and Vite (23364) survived the interruption. No Git changes made on behalf of the owner. Existing files and database preserved. Public deployment paused. Image work is DEFERRED — Separate future image improvement task.
- The original Pune probe (.local/probe.py) showed both native calls requested dessert, both lost the course in planner.py and both versions of search wrote restrict. Updated language.py, planner.py, agent.py, food.py, catalog.py and MCP schemas now retain hard preferences. Session limits replace the hidden cart write. Migration 9e227b503ca4 adds a shared cart lock. React redesign, browser preview references and production asset routes are in place.
- Verified before interruption: 88 backend passes, 80 extraction cases, 7 Vitest passes. Edge 5/6 including original messages and Hindi. The failing case timed out looking for Allergies when the form uses Allergens. No other failure recorded. Recheck build and production startup.
- The paced run completed. Preserve evals/results/review (34/40 twice locally and first live 24/40) and compact (29/40 live, 4 timeouts, one other provider failure, zero measured violations). No further full live runs needed.
- Resume by fixing the browser locator, testing the four requested variants and checking safety, reliability, UI and operator setup. Run final regression, update walkthrough and acceptance documents. No new credentials required. Physical voice, Docker Desktop and public verification remain manual.

### Targeted verification · original cravings

Backend tests/test_cravings.py checks all four phrases against the real MCP SDK in local, stubbed native-model and forced-timeout modes. Strict under excludes ₹500. The other three accept ₹500. A mixed follow-up tests a selected dish, blocked quantity change and a new topic. Four tests passed in 11.02 s. Corrected the locator in frontend/tests/cravings.spec.ts and reran the budget and unknown allergen journey successfully (4.2 s). Next check delayed checkout limits, provider failure reporting and remaining browser paths. Suggested commit subject: test: cover multilingual dessert requests across provider modes.

### 20:13 IST · backend, UI and regression complete

- Added receipt and scheduled preview checks for later chat limits in main.py, service.py and commerce.py. Updated agent.py to diversify base dishes and support comparisons and swaps. Compact provider checks, safe error labels, mobile navigation, separate card facts, production MIME handling and checkout tests are in place.
- 94 pytest passes (53.33 s). 80 language cases passed, 63 real searches, 172 cards. Alembic check and pip check clean. 7 component tests and TypeScript/Vite build passed. Production mode ASGI startup, readiness, MIME, unauthenticated MCP denial and origin rejection passed. SDK smoke discovered eight tools. Edge passed 6/6 (38.6 s) including nine screen widths and four targeted queries. Desktop and mobile evidence in docs/sweet-1440.png and docs/sweet-390.png. Current local service process 9784, Vite 23364. No new full Gemini run after resumption.
- All four searches returned Gulab Jamun (Regular) ₹151, Rasmalai ₹151, Fruit Custard ₹156 with unchanged cart. The Hindi request fell back after timeout. The other three used Gemini. The previous live full evaluation predates the last UI and safety refinements.
- Next finish release configuration checks, documentation, learning notes and acceptance summary. Suggested commit subject: fix: recheck active restrictions at checkout and improve mobile ordering.

### 20:16 IST · operator review

Confirmed the local Vite proxy covers /api only. Fixed the profile's connection instructions to use port 8000 for local MCP. Removed the duplicated status above the order timeline. Added a local-only fallback for admin dashboard summaries, using fixed files and numeric fields only. No role promotions or file imports required for local data. Docker CLI absent. YAML for Compose, Render and CI parsed. History scan covered 102 tracked paths and 102 reachable blobs with zero matching credential patterns. Next collect .local/regression-final.log and .local/latest.log, refresh the API to pick up the admin reader, finish docs and checklists. No additional model benchmark needed.

### 20:19 IST · final verification

95 pytest passed (54.72 s), Ruff clean, 7 component tests passed, Vite production build passed. The Vite watcher temporarily served an incomplete export after a source update. Verified the source, restarted Vite with --force and rechecked all five non-model journeys (5/5 in 15.4 s), including profile MCP link, group ordering and simulated checkout. Live multilingual journey passed earlier and was not repeated. Production ASGI startup and CSP, auth, readiness and asset type checks passed again. Vite and API restarted on the same ports. See docs/MANUAL_BUG_ANALYSIS.md, DISH_CLASSIFICATION_REPORT.md, LANGUAGE_EVALUATION.md and EVALUATION_FAILURE_ANALYSIS.md. Pending local documentation and final acceptance. No hosted action.

### 20:26 IST · local handoff

- Phase 11 ready for the student's local review. Updated README, architecture, safe .env.example comments, docs/PROJECT_AUDIT, evidence reports, walkthrough, demo, design and deployment guidance, LOCAL_REPORT.md, MANUAL_ACTIONS.md and both checklists. The private 21st study chapter explains the original failure, code path and interview answers.
- Verified 40 checklist rows and Markdown link targets. No exact configured credential matches across the scanned source, documentation, notes, report and compiled text files. Final repository/history heuristic scan found no matching alerts. These checks cannot rule out every kind of secret.
- Completion evidence is in LOCAL_REPORT.md. SDK smoke and production settings passed. 95 pytest, 7 component tests and six browser journeys passed. Five non-model journeys passed again after refreshing Vite. All 80 extraction checks passed. The latest completed official live run is evals/results/compact/intents-gemini-dinner.json (29/40). No need to repeat the full model run on resumption.
- Next session should first read the student's manual findings and inspect status without Git writes. Use localhost:5173 and 127.0.0.1:8000. If a restart is needed use the native commands in LOCAL_REPORT.md. Do not reset the database. Docker, physical voice, hosted CI and final student acceptance are outstanding. New image work is DEFERRED — Separate future image improvement task. Public deployment is paused until explicit approval. Git operations remain personal.

### 21:44 IST · acceptance and design review

- Inspected the previous checkpoint, uncommitted work, competition dataset notes, test suites and evaluation evidence. Reproduced overlapping focus, select and send controls in Edge at 390 and 1366 px. Before captures are private in .local/before.png and .local/before-wide.png.
- Started a new 40-case live evaluation under evals/results/acceptance. Unanchored quantity requests can now prompt clarification on model disagreement. Direct contextual edits still use deterministic commands. Recommendations expose their criteria and avoid repeated portions from one restaurant.
- Next fix the composer, forms, receipt, drawer and tracking. Then run browser and safety regression, inspect any live failures, retry provider timeouts and review free hosting. Deployment is conditional on local acceptance. Git is student-managed. Food imagery stays deferred.

### 27 December · 01:05 IST · resumed after usage interruption

- Both servers and PostgreSQL are still listening. Local files and Git work are intact. Nothing has been deployed. No Git writes or food image work.
- The new live 40-case run finished at 33/40 with zero measured violations. Only case 13 timed out and passed its independent Gemini retry. Local dinner reached 34/40. The student explicitly accepted cases 5, 6, 15, 20, 29 and 34 as release exceptions, keeping the failures in the reports. Direct dataset checks confirmed the absent dishes and branch. Minimum unit price ₹92.
- Unified multiline composer, styled native selectors, criteria, cart receipt, stale-preview handling, navigation drawers, filters and simulator timeline implemented. Seven component tests, build, six existing Edge journeys and the nine-width page matrix passed. Inspected real mobile and desktop renders. The new cancellation test had a Playwright interception race. The two sweet-search retries were interrupted before execution by the usage limit. Next fix that test, finish refinements, verify safety and migrations, retry only those two searches with isolated dinner time, and prepare the manual Git and free-host access steps.

### 01:14 IST · verification and external actions

- Fixed ambiguous removal and quantity prompts. Without a comparison anchor, sorted results now ask for a reference. After the first local run missed 22 and 53, all 80 checks passed, including 63 searches, 172 cards and five empty results. Archived both sets of results. The two timeout retries yielded one verified Gemini answer and one Hindi fallback timeout, each with three eligible sweets.
- 101 backend tests, nine Vitest tests, eight Edge journeys on freshly migrated, twice-seeded compiled app and the full SDK smoke including negative proofs and cancellation passed. Fixed test interception, a transient JSX compile error and stale toast overlap. The extra dashboard and error-state browser test is running. No npm or pip-audit findings across the audited packages.
- Pushed no Git changes. Deployment access and physical voice/Docker status requested through MANUAL_ACTIONS.md. CI now includes a Docker image build. prepare_host.py is for an empty dedicated Neon database only. Current task is final audit documentation, screenshot review and security checks. Next request the owner's reviewed push, then provision only with secure hosting access and passed gates. No public URL yet. Food images remain deferred.

### 01:18 IST · manual release boundary

- Compiled app on temporary local schema passed all 9 Edge journeys in 26.7 s. 9 Vitest tests, 101 pytest tests in 58.92 s, clean Ruff and pip check, local production ASGI checks and a simulated SDK purchase with eight mandatory tools passed. npm audit and pip-audit reported no known vulnerabilities. The signed-out 401, controlled 503 and simulated abort are intentional. An earlier Windows browser run logged one connection reset on disconnect. The final run passed.
- 65 acceptance rows, 22 private study chapters and updated screenshots, visual audit, evaluation report, walkthrough, architecture and deployment steps. Local source and history scans found no alerts across 102 tracked paths and 102 historical blobs, exact configured credential check was clear and checked Markdown links resolved. Compose, workflow and Render YAML parsed. Docker is absent and hosted CI is not yet verified. No manual voice result yet. No new dish art.
- Next action requires the student's manual Git push per MANUAL_ACTIONS.md, plus their free hosting account access. Do not stage, commit or push. No external database migration or public service has been started. On resumption verify the owner-reported revision and CI, check the two required ignored .env.deploy keys by presence only, run first-install preparation on the designated empty project after the gate, deploy one free service and perform remote checks. Keep exceptions 5, 6, 15, 20, 29, 34 visible. Do not repeat the full Gemini evaluation.

### 09:35 IST · chat history first

- The owner asked for chat history before deployment. The old browser discarded chat text on navigation. Session state contained only follow-up context. Earlier messages cannot be recovered.
- Applied additive local migration 34d1bd719aac and checked schema drift. Added conversations and chat_turns, account-owned browser-only routes, paged title search and transcripts, restore on reload, explicit resume after login, deletion confirmation and read-only snapshots without system approval fields. Existing commerce data and MCP tools are unchanged.
- History API isolation, stale version, pagination, logout/login, contextual add, deletion and non-replay tests passed. Nine component tests and production build passed. Next verify compiled browser suite and inspect the saved history screenshots. Include these new files in the owner push. No Git writes, hosting or food art changes.

### 09:38 IST · chat history verified

- All 103 backend tests passed. 9 frontend unit tests and 10 Edge journeys passed, including the new history journey. The same history test passed separately on localhost:5173. Verified fresh migration, two isolated seeds and no Alembic drift. Inspected docs/history-320.png and docs/history-1366.png. A Windows client disconnect warning occurred during the group test, with no failed assertion.
- Updated the API reference, design evidence, walkthrough, security notes and 66-row checklist. Secret and Markdown link checks clean. Local backend and Vite remain running. New browser transcripts are private to each account. Previous unsaved text is unrecoverable.
- Deployment still awaits the owner's push of the complete revision including chat history, CI/container checks and free host access. No Git writes, billing or image work. See MANUAL_ACTIONS.md.
