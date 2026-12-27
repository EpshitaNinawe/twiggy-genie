# Local review · 26 December 2026

|Requirement and location|Previous behavior → expected result|Priority and correction|Evidence and status|
|---|---|---|---|
|M1 auth.py, main.py|Isolated identity and profile required|P0 retained hashed opaque tokens, Argon2id, origin and session checks|test_auth, test_dashboard_access, buyer and group Edge tests. Verified locally|
|M2 catalog.py, food.py|Budget match could outrank intent → enforce all filters first|P1 individual tags, title exclusions and availability before scoring|63 catalogue searches, test_sweet_constraints_reach_mcp. Verified in scope|
|M3 client.py, mcp_server.py, schemas.py|Eight tools and fresh evaluation identity required|P1 added optional search fields, preserved flat SDK inputs and /mcp|smoke.py and test_tools, test_external_checkout. Verified locally|
|M4 language.py, planner.py, agent.py|Dropped dessert and Hindi → carry meaning through MCP|P1 typed Plan, number spans, limited fuzzy matching, negation, context, language selection|80 cases and Pune browser checks. Partial general-language coverage|
|M5 commerce.py, main.py, chat.py|Search wrote cart limits. Approval could survive invisible history|P0 session constraints, fresh visible preview reference for browser, later guard checks and host lock|test_no_action_even_with_cart, test_conditional_approval, test_later_chat_limits_block_existing_receipt_and_schedule, Edge reload and race tests. Verified locally|
|M6 evals|Timeout and no-match mixed in score → retain actual outcomes|P2 report provider errors, fallbacks, costs and separate clocks|40/40 samples attempted. 33 passed initially. One timeout passed separately. Six catalogue failures accepted for release. See [analysis](EVALUATION_FAILURE_ANALYSIS.md)|
|G1 Chat.tsx, comparison.py|Merged traces and misleading verification → expose actual status|P2 per-call ID, running/final state, expandable timing and verified sentences|Trace component and Edge. Provider streaming may fail|
|G2 catalog.memories, Pages.tsx|Frequent items and cost context needed|P3 non-cancelled history, average spend, forget and repeat|test_schedule_and_simulate, favourite isolation and reorder. Partial manual review|
|G3 worker.py, main.tsx|Live status and reconnection required|P2 SSE snapshots, limited polling on error, simulated timeline|test_sse_access, group and buyer flows. Long network interruption untested|
|Voice and language|Editable input and helpful failures required|P3 recognition, synthesis, stop, override, Hindi font|Component fallback passed. Physical voice pending|
|Group|Shared edits needed a host freeze|P1 migration 9e227b503ca4, host-only lock, member revalidation|Concurrency, version, lock and Edge tests passed|
|Context and extras|Time heading could override cravings|P2 context affects ranking only. Meal products, comparison, swaps, reminders, favourites and admin-only summaries|test_features, test_extra, test_cravings. Weather depends on enablement. No public trigger|
|UX|Compressed metadata and stale labels|P2 split facts, warmer visual system, mobile pages, formatted receipts|Edge at nine widths. Partial physical accessibility validation|
|Images|Existing assets preserved|DEFERRED — Separate future image improvement task.|No new audit requested|
|Release|Local evidence required before release|P4 checked Docker and CI definitions, build and FastAPI production settings|Local Docker checks deferred. Remote Docker, CI and public delivery are recorded in [release evidence](RELEASE.md)|

The full suite includes 104 backend tests. The original 43 remain, including an expanded set of allowed time-of-day labels. Additional synthetic cases exercise authenticated calls, price and quantity boundaries, injection, overnight closures, later restrictions, confirmation expiry and ownership, provider faults and concurrency. The browser suite covers real local data. CI uses synthetic data. Passing these checks cannot establish universal safety or public readiness.
