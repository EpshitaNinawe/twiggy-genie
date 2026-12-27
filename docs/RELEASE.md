# Twiggy Genie release report · 27 December 2026

**Live revision [6a3a745](https://github.com/EpshitaNinawe/twiggy-genie/actions/runs/52059042506)** passed the remote Docker build, backend and Chromium workflow. The final public Edge run passed all 10 journeys in 2.1 minutes. A test conversation survived the release and re-login. The public SDK workflow and Inspector checks passed again.

## Public access

[Website](https://twiggy-genie-czdp.onrender.com) · [API health](https://twiggy-genie-czdp.onrender.com/health) · [Catalogue readiness](https://twiggy-genie-czdp.onrender.com/ready)

The frontend and backend use the same HTTPS origin. Connect a Streamable HTTP client at `https://twiggy-genie-czdp.onrender.com/mcp`. Use [the token example](MCP.md) privately. The endpoint requires a bearer token. For the browser, register a fictional new customer with a unique password. The service simulates ordering. Avoid entering personal or payment information.

## Interface and features

The original input focus ring overlapped controls. Dish metadata ran together and mobile notices could obscure checkout. The redesign gives the composer a separate control row, keeps keyboard navigation visible, separates card facts and shows an itemized receipt, approval stage and recorded order progress. Saved chats have account-specific search, resume and deletion. Previous unsaved text cannot be recovered. See [the visual audit](FRONTEND_AUDIT.md), [desktop](sweet-1440.png), [mobile](sweet-390.png), [desktop history](history-1366.png) and [mobile history](history-320.png). These captures are local. Food image changes remain deferred.

[Requirements and bonuses](FEATURE_STATUS.md) and [the acceptance checklist](../LOCAL_ACCEPTANCE_CHECKLIST.md) contain the individual results. Core search, menu, cart, preview, confirmation, order placement, tracking and cancellation were exercised through the public SDK. The additional tests cover restrictions, group ownership, scheduled preview, favourites, language support and chat history. Voice events were simulated. Hardware speech, real mobile keyboards and physical assistive devices remain unverified. Weather is off. The operator page used controlled test data.

## Evidence

|Area|Observed result|
|---|---|
|Local backend|103 tests, Ruff and migrations passed on the initial release. The expanded local suite passed 104/104 after isolating request counters. Two independent catalogue imports and Alembic drift checks passed.|
|Local frontend|Nine Vitest checks and ten Edge journeys passed. The production build compiled TypeScript and Vite.|
|Remote builds|[Initial CI](https://github.com/EpshitaNinawe/twiggy-genie/actions/runs/52056746315) passed. Render built and served the Docker image. The owner deferred local Docker testing because the CLI was unavailable in PowerShell. No Docker configuration change was needed.|
|Public MCP|The SDK used a fresh evaluator and all eight tools through simulated ordering and cancellation. MCP Inspector independently listed the tools and searched. Missing and invalid bearer requests were rejected.|
|Public safety|Budget enforcement, approval rejection, double approval, stale proofs, cross-user proofs, replay, tracking isolation and cancellation controls passed. A second browser account could not read, resume or delete a foreign conversation. A bearer token could not open browser history.|
|Public streaming|Gemini returned three Pune dessert recommendations through incremental NDJSON. SSE reported placement, acceptance and cancellation. Reconnection preserved cancellation. A separate scheduled preview delivered a live notification and the correct price without placing an order. Explicit rejection passed.|
|Private browser sessions|The initial public pass completed nine of ten journeys. The remaining assertion detected two embedded fonts blocked by CSP. The local and deployed builds loaded 13 same-origin font faces without policy warnings. The final public composer check passed.|
|Evaluation|[All 40 attempted](EVALUATION_FAILURE_ANALYSIS.md). 33/40 on the recorded run, zero measured violations. Case 13 passed separately after timeout. The owner accepted the remaining catalogue conflicts in 5, 6, 15, 20, 29 and 34 as release exceptions. These remain failed.|
|Language|[80/80 checks](LANGUAGE_EVALUATION.md), 63 searches, 172 reviewed cards and five honest no-match outcomes.|
|Security|Configured secrets absent from the scanned index and history. Dependency audits reported no known findings. Production CSP, HTTPS cookie flags, CSRF, origin restrictions and authenticated routes were exercised. The database connection uses verified TLS. These checks are limited to the tested cases.|

On [0950cb7](https://github.com/EpshitaNinawe/twiggy-genie/actions/runs/52058209334) both attempts failed during the backend step. The first attempt logged a missing event type at the high-value approval assertion. The shared server could process over 90 chat requests in one minute, after which the rate-limit response is ordinary JSON. The test change isolates counters between tests, checks HTTP status before parsing and verifies the 90/91 limit and next-minute recovery without changing production logic.

## Operations and handoff

After a roughly five-hour gap in testing, three requests to /ready returned 502. The next probe completed successfully in 43.56 seconds. Health and the homepage responded in approximately 0.1 seconds each. An evaluator token, tool discovery, cart, menu and search worked again without a redeploy. This is consistent with a cold start. Allow two minutes before a live demonstration, check readiness and then refresh. A repeatable wake time cannot be guaranteed.

One Render Free Docker service runs in Singapore with automatic deployments disabled. Neon Free stores 120 restaurants, 3,000 dishes and application state. The owner confirmed Gemini Free. The first two Render starts failed certificate verification. Keeping full verification and selecting the installed CA bundle resolved the issue. See [deployment notes](DEPLOYMENT.md) for reproduction, free quotas and the checks behind this report.

Expect idle sleep, cold starts and provider quotas. Delayed reminders are possible. Judging-period uptime and a physical test with the development laptop off have not been established. The student handles Git, provider accounts and the final submission. Review [submission status](../SUBMISSION_CHECKLIST.md) and [manual actions](../MANUAL_ACTIONS.md). After final checks revoke the temporary Render management key. Preserve the runtime credentials. Suggested documentation commit is `Document public deployment, verification and release exceptions`.
