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
