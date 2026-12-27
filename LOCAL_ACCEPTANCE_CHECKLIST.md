# Local acceptance · 27 December 2026

Evidence refers to backend/tests, frontend/tests, frontend/src/ui.test.tsx and the [local report](LOCAL_REPORT.md). PASS applies only to the described local check. Outstanding items are listed separately.

|Acceptance condition|Result|Evidence|
|---|---|---|
|1. Both original "kuch meeta" requests are correctly understood.|PASS|cravings.spec.ts, two live Gemini searches|
|2. Sweet requests return relevant sweet dishes or an honest no-match.|PASS|172 checked cards and 5 no-match responses|
|3. Hindi requests work appropriately.|PASS|18 Hindi cases, plus targeted browser fallback|
|4. Hinglish spelling variations work.|PASS|35 Hinglish cases|
|5. Negation is handled correctly.|PASS|test_no_action_even_with_cart and language 11, 49, 50|
|6. Budget extraction works.|PASS|24 explicit ceilings plus strict and inclusive fixture cases|
|7. Search does not unexpectedly modify the cart.|PASS|63 search snapshots and test_cravings|
|8. Tool-call traces are accurate.|PASS|SDK capture and tool running/done assertions|
|9. Tool-call formatting is readable.|PASS|Trace test with two status rows|
|10. Ratings and delivery times are clearly separated.|PASS|Edge .facts three separate spans|
|11. Recommendation headings reflect actual intent.|PASS|Edge checked Kuch meetha and मीठे विकल्प|
|12. Gemini inactivity has been investigated.|PASS|Configured key, successful function calls, rate limit and timeout routes examined|
|13. Gemini and fallback routing is accurately displayed.|PASS|Two successful browser Gemini calls and two timeout fallbacks, separate targeted retry results|
|14. Food image mappings have been audited.|DEFERRED|Separate future image improvement task.|
|15. Incorrect food images have been corrected.|DEFERRED|Separate future image improvement task.|
|16. Unverified images use appropriate fallbacks.|DEFERRED|Separate future image improvement task.|
|17. UI redesign is verified at the requested viewports.|PASS|See [rendered evidence](docs/FRONTEND_AUDIT.md)|
|18. Mobile layouts have been reviewed.|PASS|Edge overflow assertions across nine widths and mobile screenshot|
|19. All mandatory MCP tools work.|PASS|test_tools and smoke.py|
|20. Evaluation token endpoint works.|PASS|Exact single-field response and repeated isolated user fixture|
|21. Authentication works.|PASS|test_auth and buyer.spec.ts|
|22. User isolation works.|PASS|test_tools and group.spec.ts|
|23. Dietary restrictions work.|PASS|test_external_edits diet matrix|
|24. Allergens are enforced.|PASS|Unknown, mixed, aliases and unavailable traps|
|25. Budgets are enforced.|PASS|Cart total and qty tests plus browser budget rejection|
|26. Confirmation IDs work.|PASS|test_external_checkout expiry, replay, owner and cart changes|
|27. Additional approval above ₹2,000 works.|PASS|₹2,000 boundary and two-step Edge checkout|
|28. Closed restaurants reject orders.|PASS|test_external_checkout closure and overnight checks|
|29. Order simulator works.|PASS|test_schedule_and_simulate, status and cancellation checks|
|30. Previous failed Gemini cases are investigated.|PASS|Nine prior cases reviewed in EVALUATION_FAILURE_ANALYSIS|
|31. Official evaluations are updated.|PASS|All 40 in each recorded run. Target missed|
|32. Additional language tests are executed.|PASS|80/80 encoded cases, LANGUAGE_EVALUATION|
|33. Additional safety tests are executed.|PASS|test_extra, test_safety and test_cravings including 4 diet contracts and 7 follow-ups|
|34. Backend tests are executed.|PASS|104 passed in 82.37 s including per-minute limit coverage|
|35. Frontend tests are executed.|PASS|9 Vitest passed|
|36. Browser tests are executed.|PASS|10 Edge journeys passed on compiled assets, including history after sign-in|
|37. Production build is verified.|PASS|Production build and local production-mode ASGI requests|
|38. Documentation is updated.|PASS|README, architecture, local report, docs and operator instructions|
|39. Personal learning notes are updated.|PASS|Private notes include debugging case and interview practice|
|40. Remaining limitations are documented.|PASS|See LOCAL_REPORT and PROJECT_AUDIT|
|41. M1 account and profile|PASS|buyer, group and cravings verify signup, logout, login, address, city, budget and allergen edits. test_auth and test_tools isolate cart and orders.|
|42. M2 discovery and menu|PASS|test_tools, test_geo, test_conflict_and_meal, audit and cravings exercise cuisine, rating, heat, tags, diet, prices, hours and ETA. Travel uses great-circle distance at 24 km/h plus prep. Without coordinates the city centroid is used.|
|43. M3 Streamable HTTP and Bearer|PASS|test_evaluator_identity_contract validates four profile diets, fresh single-field tokens and carts. SDK smoke performed eight calls by name plus negative proofs and cancellation.|
|44. M4 conversation|PASS|Recorded prompts and test_requested_followups, test_requested_searches, test_chat, test_followup_changes and replacement tests. Scope is tested phrases.|
|45. M5 deterministic safety|PASS|test_external_checkout, test_remote_no_sweet_or_injection, test_race and test_later_chat_limits_block_existing_receipt_and_schedule.|
|46. M6 execution and failure analysis|PASS|40 genuine first-turn requests. [Report](docs/EVALUATION_FAILURE_ANALYSIS.md) records one retry and unchanged grading.|
|47. All official samples successful|FAIL|33/40 first pass, 13 passed separately. Exceptions 5, 6, 15, 20, 29 and 34 explicitly accepted for release.|
|48. Composer, focus, dropdowns and mobile|PASS|audit.spec covers alignment, Hindi, active and disabled dispatch, mock speech, partial stream, stop, keyboard and retry. [Audit](docs/FRONTEND_AUDIT.md).|
|49. Live cart, preview and order tracking|PASS|Edge flows, test_schedule_and_simulate and test_sse_access cover personal and shared carts, cancellations and status history.|
|50. Preference history, repeat, favourites and scheduling|PASS|test_schedule_and_simulate, test_favorite_isolation, group, audit and repeat tests. Scheduled preview requires a separate confirmation.|
|51. Group invitations, ownership and lock|PASS|group.spec, test_group_lock_and_change, test_parallel_group and expiry checks.|
|52. Streaming, explanations and comparison|PASS|Local NDJSON, trace, controlled interruption and real SDK comparison probe. Verified public NDJSON and SSE with reconnect.|
|53. Voice input/output|PARTIAL|Event simulation, permission fallback and speech language tested. Real microphone, audio and mobile OS keyboard NOT TESTED.|
|54. Context and weather|PARTIAL|Local time ranking, previous live weather probe and outage coverage. Weather disabled by default.|
|55. Meal optimizer, comparison, constraint resolution|PARTIAL|Bundles, typed filters and lower-budget alternatives tested. Courses inferred from titles, some conflicts need clarification.|
|56. Cross-assistant state and safety summary|PASS|test_cross_channel_limits, test_auth, receipt unit and browser assertions.|
|57. Evaluation dashboard|PARTIAL|Real authorization and local report allowlist tests. Screen uses controlled fixture. No real admin account provisioned.|
|58. Migration and repeatable seed|PASS|Compiled browser harness upgraded an empty schema, verified 120/3000 twice and Alembic found no drift.|
|59. Dependency review|PASS|npm audit and pip-audit reported zero known advisories. pip check and Ruff passed.|
|60. Production configuration|PASS|Local ASGI verified production CSP, origin rejection, readiness and unauthorized MCP. Same-origin build 116.77 kB gzip main JS.|
|61. Remote Docker verification|PASS|[CI](https://github.com/EpshitaNinawe/twiggy-genie/actions/runs/52056746315) built the production image, checked packaged assets, excluded secrets and validated Compose. Local Docker testing is DEFERRED by the owner.|
|62. Hosted Actions|PASS|[Verify passed 6a3a745](https://github.com/EpshitaNinawe/twiggy-genie/actions/runs/52059042506) including Docker, PostgreSQL and synthetic browser tests.|
|63. Hosted HTTPS, incognito and public Inspector|PASS|[Public verification](docs/DEPLOYMENT.md) covered all eight SDK tools, Inspector discovery and search, 10/10 private Edge journeys after the font fix and session persistence across deployment.|
|64. Physical screen reader and keyboard|NOT TESTED|Browser automation is limited to the tested Edge paths.|
|65. New food photographs|DEFERRED|Excluded by the owner.|
|66. Persistent chat history|PASS|test_history and history.spec verify search, navigation, private cross-login restore, stale revision rejection, pagination, confirmation isolation and cascade deletion.|
|67. Local Docker and Compose|DEFERRED|Owner reports Docker Desktop installed and CLI unavailable in PowerShell. No local container test.|

The owner authorized a free release after acceptance. The six documented exceptions do not block release. Free hosts, owner push, Docker build and remote testing are recorded in [release evidence](docs/DEPLOYMENT.md).
