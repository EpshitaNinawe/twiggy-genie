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
