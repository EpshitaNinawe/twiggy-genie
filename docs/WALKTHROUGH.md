# Walkthrough rehearsal

### 30 seconds
Twiggy Genie is a simulated food-ordering service for six Indian cities. A user can describe dinner in English or Hinglish, or use a compatible external assistant. Gemini proposes a structured request. The application uses authenticated MCP tools to check the catalogue, enforce restrictions and prepare a preview. Only a validated confirmation can create an order.

### One minute
Start with the introduction. Add the scale of 120 restaurants and 3,000 dishes. Show why a cheap dish and a separate vegetarian dish cannot jointly satisfy one request. Explain how the exact same transaction handles React and external clients. Mention that the proof expires, and high totals need a separate challenge. Close with the real evaluation result in README and one limitation.

### Three-minute architecture explanation
* 0–45 seconds. Draw Browser → REST → Service → PostgreSQL. Add Chat → Planner → MCP Client → /mcp → same Service. The model only proposes parameters.
* 45–90 seconds. Trace the authenticated owner, city centroid, opening window, hard filters and weighted ranking. Explain why text descriptions are excluded.
* 90–135 seconds. Open commerce.py. Trace cart lock, snapshot, preview and locked proof consumption. Show the stale-version and challenge branches.
* 135–180 seconds. Explain durable transitions, SSE invalidation, evaluation isolation, the six catalogue conflicts and the public deployment.

### Five-minute demonstration
1. Start in a fresh session. Pick a city with currently open restaurants. Show Preferences and a private cart.
2. Ask for spicy food with a budget. Point out the provider label, actual MCP trace and eligible cards. Choose an available dish.
3. Edit quantity. Generate a preview and reject it. Show that there is no purchase. Preview again and confirm.
4. Watch the Orders page. Cancel early or show normal progression. Explain the order history retained after closing the browser.
5. Show smoke.py output, a passing trap and a failing evaluation report. Never open the real .env on screen.

### 18-minute mock interview
Spend two minutes on the pitch, three on request flow, three on constraints, three on concurrency and consent, two on Gemini/MCP, two on evaluations and three on failure recovery, deployment and AI disclosure. Practice answering without reading. Open only the file that proves each claim.

Read first in backend/app: service.py, commerce.py, catalog.py, auth.py, mcp_server.py, client.py, planner.py, agent.py, chat.py and worker.py. Then inspect frontend/src/Chat.tsx, main.tsx, backend/tests/test_contract.py and evals/run.py.

Hard follow-ups include proving consent for a remote host, avoiding duplicate jobs after restart, interpreting a low late-night score, and failure of an order response after a database commit. Explain limitations instead of claiming universal safety. Codex generated this project and tests. Identify your personal review work only once you have done it.

## Question bank

### 1. What does Twiggy simulate?

A food marketplace with catalogue, cart and simulated delivery. It never charges a card.

### 2. What are the three compulsory pieces?

The commerce API, a remote MCP server and the Genie website.

### 3. Why a modular monolith?

One database transaction can protect the whole checkout and the same logic serves REST and MCP.

### 4. Where is the trust boundary?

The API verifies the session. Commerce verifies facts and permissions even when a client claims to have checked them.

### 5. Why keep the dataset private?

The student has permission to use it for the project. Public redistribution has not been established.

### 6. How does React start?

index.html loads src/main.tsx. createRoot renders a router under QueryClientProvider.

### 7. Why use client routing?

Navigation between chat, orders and settings reuses the account shell and live subscription.

### 8. What is a hook?

A React function such as useState that connects a component to state or other React features.

### 9. What does useEffect do here?

It opens EventSource on mount and closes it on unmount or group change.

### 10. Why invalidate queries?

The server may have changed the cart through a different client. Refetch retrieves authoritative values.

### 11. How is the cart responsive?

CSS switches the fixed side column to a toggleable drawer on narrower screens.

### 12. What if speech recognition fails?

The composer displays a notice and keeps typed input available.

### 13. Why place a transcript in the input first?

Users can correct speech recognition before submitting an instruction.

### 14. How do you render untrusted names?

Plain JSX expressions escape text. Avoid injecting HTML.

### 15. Why a lazy dashboard?

The chart library need not load with customer screens.

### 16. What does an HTTP method express?

The intended operation. GET retrieves, POST issues a command, PUT replaces a profile.

### 17. Why use JSON?

Clients in different languages can exchange structured values with explicit field names.

### 18. What does FastAPI Depends do?

It resolves a dependency such as current before executing a protected route.

### 19. What is Pydantic doing?

Converting and validating request fields against declared shapes and bounds.

### 20. Why use 401 and 403 separately?

401 asks for a valid identity. 403 denies a known identity a protected operation.

### 21. Why return 409?

The requested operation conflicts with current state, such as a stale preview.

### 22. What happens to invalid quantities?

The schema rejects out-of-range requests. Commerce also checks the resulting accumulated amount.

### 23. Why exclude user IDs from write arguments?

The authenticated session supplies ownership. A caller could invent another ID.

### 24. How does signup create a cart?

auth.create flushes the user to obtain its ID, adds profile and cart and issues a session in one transaction.

### 25. Why Argon2id?

It is an established memory-hard password hash with library-managed salts and parameters.

### 26. What does logout revoke?

The current session row and browser cookie. A separately issued bearer expires independently.

### 27. What is the role of HttpOnly?

It prevents direct JavaScript reads of the cookie. Script injection can still initiate requests.

### 28. How are browser writes defended?

SameSite cookies, an exact allowed Origin and the X-Twiggy header for cookie writes.

### 29. Why can the evaluator skip signup?

The competition needs a fresh disposable identity for every supplied profile.

### 30. Can an evaluator become admin through JSON?

No. Unexpected fields are rejected and account type is set in Python.

### 31. What is an ORM?

A mapping from Python objects and expressions to database tables and parameterized queries.

### 32. What is a foreign key here?

Dish.restaurant_id must reference an existing restaurant.

### 33. Why integer rupees?

All source amounts are whole INR. Addition and comparisons remain exact.

### 34. What does flush do?

It sends pending statements to the database inside the transaction without making a final commit.

### 35. What does rollback save us from?

If replacement fails, the deleted original line is restored with the transaction.

### 36. How do migrations differ from seed data?

Migrations change the table structure. Seeding populates catalogue rows.

### 37. Why ignore CSV during import?

The CSV is a duplicate representation. JSON preserves typed lists.

### 38. Why index city and restaurant_id?

They constrain high-frequency joins to fewer candidate rows.

### 39. Why save item snapshots?

An old purchase should retain the original name and price if the menu changes.

### 40. How are simultaneous edits managed?

The cart row is locked and optional versions detect changes since the screen was loaded.

### 41. What if two placement requests race?

The second locks after the first commits and encounters a used proof or changed version.

### 42. What is idempotency in this project?

Repeating a placement cannot create another order. The retry may receive an error instead of the original result.

### 43. Why does the confirmation ID live in code?

Application state must bind one server-validated snapshot to an authenticated session and explicit approval. The model cannot manufacture authority.

### 44. What invalidates a preview?

Expiry, rejection, consumption, material cart or profile changes and mismatched live facts.

### 45. Does a valid external confirmation prove consent?

No. The host still needs to show the preview and obtain a human decision.

### 46. What happens at exactly ₹2,000?

One valid approved preview suffices. The second stage starts strictly above this total.

### 47. Why is a boolean inadequate for the second approval?

Any caller could assert it on the first request. The nonce only exists after a valid first submission.

### 48. How do we stop a second order from a different preview?

Placement clears the cart and advances its version so sibling proofs are stale.

### 49. Why one restaurant per cart?

One kitchen can share preparation and one travel estimate. Cross-restaurant fulfillment would need separate orders.

### 50. How does the ETA work?

Maximum preparation plus straight-line travel rounded up at 24 km/h.

### 51. How does the system handle missing user coordinates?

Use the mean restaurant coordinates for the profile city.

### 52. Why is ETA an estimate?

Great-circle distance ignores real roads, weather, queues and traffic.

### 53. What happens at midnight?

A window that wraps midnight uses time after opening OR before closing in India time.

### 54. Why check is_open twice?

A listing can close after recommendation. Placement must verify availability again.

### 55. What if a restaurant has one cheap meat dish and expensive veg food?

The same dish must satisfy all active filters, so this cannot fake an affordable vegetarian match.

### 56. How are diets ordered?

Jain is the most restrictive, followed by vegetarian, eggetarian and unrestricted nonveg.

### 57. What does an empty allergen list imply?

Only that no conflicts were listed. It cannot certify real food.

### 58. How are multiple allergies handled?

Normalize aliases and take the union of saved and current exclusions, then intersect with each dish.

### 59. Why filter under 300 at 299?

The currency unit is one rupee and under is strict.

### 60. Why recalculate totals after quantity changes?

A single affordable dish may exceed the cap when ordered twice.

### 61. What is MCP?

A protocol for exposing structured capabilities to connected clients. Here it carries commerce tools.

### 62. What does initialize negotiate?

Protocol version, client and server information and supported capabilities.

### 63. Why Streamable HTTP?

The evaluator and other hosts can connect remotely without spawning a local process.

### 64. What is tool discovery?

The client requests tool names, descriptions and input and output schemas.

### 65. Where are schemas defined?

Annotated functions in mcp_server.py and Pydantic models in schemas.py.

### 66. How does Genie connect?

client.connect opens an authenticated httpx client, the SDK transport and a ClientSession.

### 67. Why a stateless MCP transport?

Every call authenticates and durable state lives in PostgreSQL.

### 68. Why does a successful HTTP response sometimes contain an error?

The protocol can deliver a successful exchange containing a business rejection. Check ok, code and isError.

### 69. Can all AI assistants connect?

Only hosts supporting the transport and configured authentication. OAuth-only hosts need more work.

### 70. What proves MCP is real?

The tests open actual sockets, negotiate a client and exercise all eight tools.

### 71. What is native function calling?

Gemini returns a named function with typed arguments that application code validates.

### 72. How does the agent decide whether to ask or act?

It checks verbs, parsed constraints, current choices and cart references. Missing targets trigger clarification. Placement has a separate exact approval gate.

### 73. Why not hand the model all database data?

It adds privacy risk, prompt injection exposure, latency and opportunities to invent facts.

### 74. What limits agent execution?

A turn deadline and seven-call ceiling prevent runaway execution.

### 75. What if Gemini goes offline?

The local parser handles supported patterns and the UI reports the fallback.

### 76. How does make it two work?

Resolve an existing cart target, then use set with quantity two and the observed version.

### 77. What protects against a malicious description?

It never enters the model prompt or discovery output. The service still checks every operation.

### 78. What is a hallucination risk here?

Invented price or availability. The UI uses actual tool fields.

### 79. What is stored across turns?

Recent choices, quantity, limits, selected item and pending proof, scoped to a session.

### 80. How is long-term memory different?

It is derived from authorized previous noncancelled purchase snapshots across sessions.

### 81. How do we forget preferences?

Move the user's cutoff timestamp forward while keeping historical orders intact.

### 82. Why SSE for tracking?

The server pushes updates one way and browsers reconnect without a custom bidirectional protocol.

### 83. When would WebSockets help?

For continuous bidirectional updates such as a real-time multi-person editor.

### 84. What is NDJSON?

Each line is a complete JSON event. The client buffers partial chunks until newline.

### 85. What if a client disconnects during placement?

Do not repeat blindly. Inspect order history before deciding what to do.

### 86. How does the simulator survive restarts?

It derives overdue transitions from stored timestamps and advances only valid active states.

### 87. What stops cancelled orders resuming?

CANCELLED is outside the query's active lifecycle states.

### 88. How is a group joined?

The server hashes a private invitation, checks expiry and city, and records membership.

### 89. How is an item assigned to a participant?

The line key includes the authenticated owner and shared cart ID.

### 90. What can a schedule do?

Prepare a fresh preview for an unchanged cart. Only a later confirmation can purchase it.

### 91. What optimization is implemented?

Enumerate distinct dishes for up to three inferred courses within one restaurant, then rank affordable bundles.

### 92. What are hard and soft constraints?

Diet, budget and availability determine eligibility. Rating and preferred spice influence ordering.

### 93. What if no exact result exists?

Show a feasible ETA or budget threshold, or ask about an alternative. Do not weaken allergies or diet.

### 94. How do you measure task success?

Count cases whose independent state and observed-event checks pass and divide by cases executed.

### 95. What is p95 latency?

The nearest-rank time at or below which roughly 95 percent of measured cases finished.

### 96. How are token costs estimated?

Multiply measured input and output counts by configured per-million prices, then divide by one million.

### 97. Explain one real evaluation failure.

An early controlled run missed clarification on case 4. Codex inspected the decision boundary. A vague request could become an unconstrained search. The revised planner asks when neither parser has a usable target. The regression log records the outcome.

### 98. Why Docker?

The images package runtime versions and build steps. Data and credentials remain outside layers.

### 99. What does CI verify?

The workflow defines a PostgreSQL service, dependency installation, lint, migration, tests, production build and headless browser steps. [Verify passed on c47e8d6](https://github.com/EpshitaNinawe/twiggy-genie/actions/runs/52056746315). It builds the production image and runs Playwright against synthetic fixtures. The public browser check also exercised production CSP and caught two inlined fonts.

### 100. How would you scale safely?

Coordinate rate limits and chat locks across instances, add a durable scheduler, bounded pools, pagination and push invalidation.

### 101. What did AI contribute?

Codex produced code, tests and documentation. Gemini interprets requests at runtime. Explain which parts you personally checked without claiming reviews you did not do.

### 102. What would you improve first?

Inspect failed searches with sanitized traces, improve general intent extraction, then retest without changing safety requirements.

## Current demonstration

Begin with the student's [Pune failure](MANUAL_BUG_ANALYSIS.md). Show the user input, required tags, one authenticated search and unchanged cart. Use [the demo sequence](DEMO_SCRIPT.md). In the final browser verification, both original messages used Gemini. The exact Hindi request used local fallback. The [latest controlled benchmark](EVALUATION_FAILURE_ANALYSIS.md) recorded 29/40 and five provider failures. Earlier aggregate results in this guide describe earlier runs.

## Interview rehearsal · current implementation

1. **Why keep confirmation in code?** The model can misunderstand. commerce.verify binds a random reference to one owner, snapshot, cart version and expiry. commerce.place locks cart and proof, checks again and consumes the proof in the purchase transaction. A remote client must still obtain human consent. Follow-up — what stops a double click? The second transaction observes a used proof.
2. **When does Genie ask?** A valid read can proceed. A write needs grounded language and an identifiable target. Vague instructions or multiple plausible items need a question. Acceptance requires a current preview. Follow-up — “haan lekin do kar do” changes quantity and triggers a fresh review.
3. **Which failure influenced the design?** A Pune search fit the price yet suggested rice. Comparing model fields to MCP arguments located a lost category, and the full basket comparison found a hidden version change. Follow-up — regression tests must assert relevance and side effects.
4. **How was AI involved?** The student supplied requirements and manual observations. Codex wrote and tested code and documentation. Gemini is a separate runtime interpreter. Explain which checks you personally performed. Follow-up — an automated test is evidence only for the scenario it ran.
5. **Did Gemini misunderstand dessert?** Both instrumented responses included dessert. The prior merge discarded a single course. Rules recognized only price. Follow-up — a provider badge cannot establish end-to-end correctness.
6. **How does the app understand Hindi?** language.normalize handles Devanagari numbers and domain words. numbers consumes time and price spans before quantity. planner.local applies negation, then a validated native proposal may narrow a search. Follow-up — “methi” stays separate.
7. **How is relevance protected?** food.tags_for maps normalized menu names. catalog.search checks required tags before scoring. food.valid rejects mismatched final cards. Follow-up — no valid sweets means a no-match answer.
8. **What supports the visual presentation?** Existing artwork is illustrative. Text carries official safety information and checkout works independently of visual content. Additional image work was postponed.
9. **What if the provider times out?** Use the same typed local plan and actual MCP tools. Disclose the fallback and count a failed Gemini verification. Follow-up — a longer timeout may improve completion but costs tail latency.
10. **How do you prove the tool executed?** Inspect ClientSession.call_tool arguments, the SDK result and actual state, then match running and completion events by ID. Follow-up — a rendered spinner alone cannot prove a server call.

## Release review questions

**Why did the original sweet search return unrelated food?** The local parser missed meeta. A model proposal included dessert as a course but the old merge removed it. The budget survived and unrelated candidates ranked highly. Normalization now emits sweet and dessert tags, MCP forwards them, the catalogue filters before scoring and the caller rechecks each result. Search no longer writes a restriction into the basket.

**How do you diagnose the earlier token rejection?** The exact original header and rejection were not preserved. A 401 means the service lacked a valid, unexpired bearer session for that request. Check the exact /mcp path, Streamable HTTP, one Bearer prefix, no JSON wrapping and a fresh token issued by the same database. A browser cookie does not authenticate MCP. A disallowed origin yields 403. The owner subsequently verified Inspector locally.

**When does the agent ask?** It asks for missing quantities, ambiguous items and uncertain edits. “Do kar do” can set the last grounded item to two. “Haan lekin quantity change karo” cannot approve anything. A fresh preview creates a random ID whose digest binds owner, cart version, snapshot and expiry. A row lock and a consumed marker prevent duplicate orders. Totals above ₹2,000 require a separate challenge. Catalogue descriptions do not enter the model instruction path.

**How was this evaluated?** Report 33/40 and the separate successful retry. Six cases remain unsuccessful. See [the raw run and analysis](EVALUATION_FAILURE_ANALYSIS.md) and [Edge review](FRONTEND_AUDIT.md). Explain the difference between fixture speech, real provider timing, local protocol verification and public readiness.

**Where is chat history stored?** React previously lost messages on unmount. PostgreSQL now stores each browser thread and ordered replies under the signed-in owner. Start a new chat, then open History, find the first title and resume. Saved receipt facts display without a working approval button. A checkout requires another fresh preview. Deleting the chat removes its turns, leaving the commerce records alone.

## Public release rehearsal

Open [the live app](https://twiggy-genie-czdp.onrender.com) in a private window. Show the verified 120 and 3,000 counts in [readiness](https://twiggy-genie-czdp.onrender.com/ready). Explain the cookie and bearer boundary, why a saved receipt cannot authorize an order, and how a cart change invalidates the pending proof. During deployment a synthetic chat survived the new container. Explain which rows live in Neon. Public Inspector covered discovery and search. The independent SDK covered all eight tools, rejection and replay. Mention the first failed font check, the unchanged security policy and the final ten passing browser journeys. See [the release record](RELEASE.md).
