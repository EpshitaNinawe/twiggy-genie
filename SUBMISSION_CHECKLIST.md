# Twiggy Genie submission audit

Audit date 27 December 2026 IST. Evidence applies to the deployed application at `6a3a745` and the public documentation baseline at `adf2df1`. The latter changed only Markdown. The owner handles publication of this final documentation review and submission. The form has not been submitted.

|Submission requirement|Status|Evidence|
|---|---|---|
|Public GitHub repository|PASS|Anonymous web and [repository API](https://api.github.com/repos/EpshitaNinawe/twiggy-genie) requests succeeded. Visibility was public and the repository was not a fork.|
|Created after the brief unlocked|PASS|GitHub created_at was 2026-12-26 09:21:34 UTC, or 26 December 2026 at 14:51:34 IST. This is after 21 December at midnight in either zone.|
|Genuine development history|PARTIAL|[Five commits](https://github.com/EpshitaNinawe/twiggy-genie/commits/main/) on 26 and 27 December included substantive application, font, test and documentation changes. CI shows the failed intermediate revision and a later fix. The supplied requirements call for genuine progress across the window. Metadata alone cannot certify authorship or an organizer's minimum cadence.|
|Latest application code and deployment|PASS|All 209 public tree entries at adf2df1 matched local Git blob IDs. Render reported 6a3a745 live. The subsequent diff contained 20 Markdown files only. Two production JS bundles and CSS matched the compiled files byte for byte.|
|GitHub Actions|PASS|[App workflow](https://github.com/EpshitaNinawe/twiggy-genie/actions/runs/52059042506) and [documentation workflow](https://github.com/EpshitaNinawe/twiggy-genie/actions/runs/52091541536) passed. Both earlier attempts at 0950cb7 failed the backend step. The test counter fix preserved the production limit.|
|Repository secret scan|PASS|No exposed credential identified in the audited workspace, Git index, configuration, build assets, reports and live JS/CSS. No staged changes at audit time. Ignored credential stores were only used privately to check for exact matches.|
|Historical secret scan|PASS|Compared all five public commit trees with local history. Scanned 279 index and historical blobs plus commit objects. No configured credentials matched. Reviewed the template, test login fixture and Compose substitutions flagged by patterns. No rotation incident identified.|
|Private inputs and learning notes|PASS|Git ignore checks included .env, .env.deploy, raw intents and learning notes. No private tree paths occurred in reachable history. Only the data guide and synthetic fixture are tracked under data.|
|Public HTTPS and private browser|PASS|A new Edge context with zero cookies loaded the homepage over HTTPS, registered a synthetic user, got three eligible Gemini recommendations, edited the cart, rejected the first preview, approved another, tracked and cancelled, then signed out and back in. The 375 px layout had no page overflow. The earlier final public suite passed 10/10.|
|Works independently of the development laptop|PASS|Edge allowed only requests to the Render HTTPS origin. No other origin was requested. Render runs the server, agent and assets. Neon persisted the chat across a redeployment. No manual power-off trial was performed.|
|Availability through 31 January 2027|PARTIAL|See [hosting risks](#availability-through-31-january-2027). The live site recovered after idle time. Future uptime and monthly headroom cannot be certified today.|
|GitHub link|PASS|[Repository](https://github.com/EpshitaNinawe/twiggy-genie) opened anonymously.|
|Working solution link|PASS|[Website](https://twiggy-genie-czdp.onrender.com) loaded without a hosting login. [Readiness](https://twiggy-genie-czdp.onrender.com/ready) returned 120 restaurants and 3,000 dishes.|
|README completeness|PASS|[README](README.md) covers the task, setup, stack, tools, status, deployment, test commands, measured results, cost caveat and limitations. The audit corrections clarify feature categories and which token origin to use.|
|.env.example|PASS|[Server template](.env.example) and [browser template](frontend/.env.example) reviewed against runtime configuration. Password and key slots are blank or placeholders. No secret is needed in the browser.|
|Test login instructions|PASS|Fresh fictional registration and sign-in from the README were exercised. There is no shared demo credential.|
|Feature status|PASS|[Feature matrix](docs/FEATURE_STATUS.md) and [acceptance evidence](LOCAL_ACCEPTANCE_CHECKLIST.md) separate verified functions, partial extras and deferred checks.|
|AI usage log|PASS|[AI usage log](docs/AI_USAGE_LOG.md) returned HTTP 200 anonymously and matched the tracked file.|
|Architecture document|PASS|[Architecture](ARCHITECTURE.md) reviewed against app, database and deployment configuration. Includes browser, authentication, MCP, agent and checkout flows.|
|Architecture diagram|PASS|Mermaid component, sequence, state and deployment diagrams checked against actual routes, service boundaries and lifecycle.|
|Database model|PASS|ER relationships include accounts, sessions, conversations, turns, catalogue, carts, proofs, purchases and transitions. Checked against backend/app/db.py and the migrated hosted revision.|
|Engineering trade-offs|PASS|Architecture and [decision record](docs/DECISIONS.md) explain the single process, synchronous database access, opaque sessions, transaction locking and bounded planner.|
|Required endpoints unchanged|PASS|POST /api/eval/token returned exactly one token field for veg, jain, eggetarian and nonveg with Pune, peanuts and INR 500. A repeated veg request produced a fifth distinct session and private cart. Missing and invalid bearer requests to /mcp returned 401.|
|Exact eight MCP tools|PASS|The actual SDK listed exactly search_restaurants, get_menu, add_to_cart, view_cart, preview_order, place_order, track_order and cancel_order, each with input and output schemas.|
|Public MCP connection|PASS|Streamable HTTP at `https://twiggy-genie-czdp.onrender.com/mcp` completed the eight-tool ordering flow. Rejected missing, invalid, foreign, expired and reused confirmations. The expiry check waited the full 300-second lifetime. A fresh approval then succeeded. Verified tracking and cancellation. Inspector separately listed tools and searched.|
|Evaluation results available|PASS|[Recorded acceptance run](evals/results/acceptance/intents-gemini-dinner.md), [retry](evals/results/acceptance/retry/intents-gemini-dinner.md) and [failure analysis](docs/EVALUATION_FAILURE_ANALYSIS.md) are tracked. No new grading run or expectation changes.|
|All sample cases successful|FAIL|33/40 first pass, 82.5%, zero measured violations, mean 1.25 calls and 3,929 ms, total model cost unknown. Case 13 passed separately. The owner accepted only 5, 6, 15, 20, 29 and 34 as release exceptions. This is not a claim of organizer approval.|
|Known limitations|PASS|[Release report](docs/RELEASE.md) documents simulated ordering, catalogue limits, provider fallback, speech and device coverage, weather, operator fixtures and cold starts.|
|Physical voice and assistive hardware|NOT TESTED|Browser events and layout tests do not establish hardware performance.|
|Local Docker and food images|DEFERRED|Owner deferred both. GitHub built the container and verified Compose. Render ran the production image.|

## Availability through 31 January 2027

[Render Free](https://render.com/docs/free) can sleep after 15 minutes. One continuously running January instance would use 744 of 750 monthly workspace hours. Bandwidth, builds, workspace usage and provider enforcement still matter. The service uses external Neon storage. Render's short-lived free database is not part of this deployment.

[Neon Free](https://neon.com/pricing) is a permanent tier with a monthly project allowance of 100 CU-hours, 1 GB storage and 5 GB transfer. At 0.25 CU this is roughly 400 active hours. While the web service is awake its simulator polls the database. Continuous activity could exhaust the allowance before month end. Check the Neon console and Render usage dashboard during judging. [Gemini quotas](https://ai.google.dev/gemini-api/docs/rate-limits) can also limit responses. Use ordinary browsing or the local rules fallback when the provider is unavailable.

No fixed hosting termination date was identified for this combination. After an earlier five-hour testing gap, three readiness probes returned 502 before a successful request took 43.56 seconds. Check readiness before a demonstration and allow time for recovery. Leave the existing services on free plans and keep credentials private.

## Final owner review

Review and publish the documentation changes, check the resulting GitHub Actions job, confirm the organizer's original commit-history and data terms, and submit the repository and website links personally. The form preview is a local reference. Keep it outside the commit. Revoke the temporary Render management key after verification. Preserve the runtime database and Gemini credentials.
