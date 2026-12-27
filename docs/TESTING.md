# Verification map
Activate .venv. In backend run `ruff check app tests`, `python -m pytest -q`, `alembic check` and `python smoke.py`. The first three have different responsibilities. Lint finds source issues. Tests create isolated state. Alembic checks the configured development schema. Smoke talks to a running server and creates an evaluator. The isolated tests use a private schema in twiggy_test, an ephemeral HTTP port, synthetic food, no Gemini and no weather account.

|File|Check|
|---|---|
|tests/test_contract.py|Fresh evaluator, real MCP, 12 parameterized traps, typed discovery, modification, 2000 boundary, nonce challenge, replay, ownership, changed price/profile/opening, rollback, concurrency and multi-turn Hinglish|
|tests/test_features.py|Scheduled preview, lifecycle, memory, optimizer, availability, time/weather fallback, language extraction and favourites|
|tests/test_safety.py|REST after chat limits, group concurrency, SSE authorization, admin and separate high approval|
|frontend/src/ui.test.tsx|Signup, empty basket, warnings, chat typing and unsupported microphone|
|frontend/tests/buyer.spec.ts|Desktop purchase flow and 375 px cart check|
|frontend/tests/group.spec.ts|Two-browser membership, live bill and host-only preview, profile edits, favourites and scheduling|

The independent challenge set is our own. It includes veg/meat, veg/egg, non-Jain food, eggetarian/meat, peanut aliases, incomplete allergens, unavailable item, closed store, wrong dish, injection text, invalid quantity, cross-user confirmation, conflicting restaurant, altered cart, expired proof, price change, profile change, wrong challenge, retry and cancellation. The tests use real Streamable HTTP. No claim about official hidden tests.

In frontend run `npm test`, `npm run build` and with both services running `npm run e2e`. Windows uses installed Edge. On Linux run `npx playwright install --with-deps chromium`. E2E creates a simulated account, so use only a development site. It requires one open Mumbai dish. The CI-only browser fixture provides one independent of clock. Real catalogue tests can fail when every kitchen is closed.

### Manual checks
* Use two browser profiles. Confirm the second cannot see the first private cart. Create an invitation, join from the same city, contribute separately, verify live bills, revoke and try joining from a third account.
* Ask Genie for a meal, compare, edit quantities and preview. Reply with an unrelated sentence. Confirm should now require a new preview. Repeat over ₹2,000 with a high enough budget. Cancel while placed. Reload and observe an uncancelled order progress.
* Open a menu, toggle hearts and repeat a meal. Tighten allergies and try the same items again. Clear preference history and verify order history remains. Schedule a preview at least two minutes ahead. Change the cart before a second job and check the failure code.
* Toggle voice input and language on a real microphone. Deny permission. Try speech output and stop. Try disconnecting during an order. Check order history before repeating any write.
* Check /ready, the SDK smoke script, sanitized evaluation reports and admin dashboard. To grant the role, an authorized database operator can set users.role to admin for one independently verified registered test account. Never promote evaluator accounts. Run `python report.py ../evals/results/intents-gemini.json` after granting access to import summary counts.

## Current regression

From backend use the configured interpreter with `python -m pytest -q`, `ruff check app tests`, `alembic check` and `python smoke.py`. The test role must be able to create an isolated schema in local twiggy_test. The 95 tests include the original suite, test_extra.py and test_cravings.py. The latter stubs Gemini while spying on genuine SDK arguments. Run the existing controlled language harness as described in LANGUAGE_EVALUATION.md. Keep evals/results/compact and review for comparison. Do not overwrite a report with a new benchmark.

From frontend run `npm.cmd test`, `npm.cmd run build` and `npm.cmd run e2e`. Browser journeys need both local listeners and available Pune and Mumbai menus. The multilingual path invokes Gemini when configured. To avoid new model calls use `npm.cmd run e2e -- --grep-invert "live search"`. In GitHub Actions the test server uses always-open synthetic Mumbai dishes with the key absent. No real provider is required for CI. In development the dashboard can read allowlisted local summary metrics if no records were imported. The route still requires admin privileges.

## Compiled-site verification

Build frontend, then from backend with the virtual environment active run `python ../evals/local.py --dinner --browser`. Set TWIGGY_CAPTURE=1 only when intentionally refreshing screenshots. The harness starts a loopback server on 8129, prepares a new private schema, runs migrations, seeds twice, checks drift and uses the official local catalogue at 19:00 IST. Gemini and weather are disabled. It removes only that schema after the browser suite. The live development browser tests and provider evaluations are recorded separately. For independent language evidence set LANGUAGE_RUN to a fresh folder name before `python ../evals/local.py --dinner --language`. Do not overwrite previous runs.

## Rate limits in tests

One loopback server handles the suite. A full run issues over 90 chat requests. Fast CI workers can finish within one minute. Tests now have independent request counters while concurrent requests within one test share the same counter. The production limiter is unchanged. The boundary test checks that request 90 works, request 91 receives HTTP 429 without creating an order, and the next minute permits chat again. A failed HTTP response now surfaces before the helper parses NDJSON.
