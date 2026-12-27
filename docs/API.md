# HTTP contract
Local API at http://127.0.0.1:8000 with interactive request models at /docs and machine-readable definitions at /openapi.json. Send JSON. Browser writes include X-Twiggy: 1. The Vite development proxy and integrated deployment keep calls same-origin. Bearer tokens work for protected data resources. Signup returns 201. Common statuses are 401 for expired identity, 403 for denied access, 404 for inaccessible objects, 409 for conflicts, 422 for malformed input and 429 for throttling. A high-value challenge is a structured continuation with ok=false. Read code before proceeding.

|Method and path|Request → result|
|---|---|
|GET /health, /ready|Process liveness, then exact catalogue counts|
|GET /api/chats|Browser only. Optional q searches titles and offset pages through 30 entries at a time.|
|GET /api/chats/current|Most recent 30 turns for the current browser thread, or null.|
|GET /api/chats/{id}?before=N|Earlier messages in the owner's conversation.|
|POST /api/chats/{id}/open|Select the owner's thread and restore conversational context without confirmation capabilities.|
|DELETE /api/chats/{id}|Permanently delete the owner's transcript and clear session pointers. Cart and orders are independent.|
|POST /api/signup|name, email, password (10–128), profile → cookie|
|POST /api/login, /api/logout|email/password → cookie, logout revokes current session|
|GET /api/me, PUT /api/profile|Read name/role/profile, replace profile → current cart issues|
|POST /api/token, /api/eval/token|Authenticated browser → one-hour bearer, public evaluator profile → fresh bearer|
|POST /api/restaurants/search|Search → restaurants with matches, count, alternatives, optional meals and context|
|GET /api/restaurants/{id} or /menu appended|Restaurant metadata and all dishes with availability, reason and eligibility|
|GET /api/dishes/{id}|One priced dish card|
|GET or POST /api/cart|Read or edit → current basket, items, totals, version, bills and issues|
|POST /api/orders/preview|{} or stricter limits → basket, address, expiry and confirmation_id|
|POST /api/orders, /api/orders/reject|confirmation_id, optional challenge → order, challenge or revocation|
|GET /api/orders, /api/orders/{id}|Latest 50 purchases or a single order with transition history|
|POST /api/orders/{id}/cancel|Cancel while placed or accepted|
|GET /api/favorites, POST /api/favorites/{id}|List and toggle a dish or restaurant|
|GET or DELETE /api/memory|Order-derived frequencies or advance the memory cutoff|
|GET or POST /api/groups|List memberships or issue a host invitation with budget|
|PUT /api/groups/{group}/lock?locked=true|Host freezes edits and joins. Set false to unlock. Changes invalidate old proofs.|
|POST /api/groups/join|invite → shared cart ID|
|DELETE /api/groups/{id}|Revoke link. Optional member query also removes that participant and lines.|
|GET or POST /api/schedules|Last ten jobs or submit due as Unix seconds within 30 days|
|GET /api/events|Authenticated SSE snapshots of cart version, order states and ready schedules|
|GET /api/activity, /api/dashboard|Private actions, admin aggregate metrics|
|POST /api/chat|message, optional reset, language (auto, en, hi, hinglish) and preview_ref for browser approval → newline-delimited intent, tool, choices, comparison, meals, text, preview, warning, order, cart, error and end events|

Use ?group=ID on cart, events and preview for shared shopping. Confirmation binds the cart automatically. A profile requires city and diet. Optional fields are address, paired lat/lng, allergens array, budget and spice. Search supports tags (all required), exclude, target_price (soft), query, restaurant_name, dish_name, cuisine, city, min_rating, min_price, max_price, spice_level, min_spice, max_spice, diet, allergens, budget, max_eta, quantity, page, limit, sort, courses and context. Budget is inclusive. Eligibility and availability differ. A closed menu can be inspected.

Example edit payloads
```json
{"operation":"add","dish_id":"D0001","quantity":1,"budget":500}
```
```json
{"operation":"replace","dish_id":"D0001","replace_id":"D0002","version":2,"quantity":1}
```
IDs illustrate shape only. Select available dishes from authenticated results. A basket response includes cart_id, version, items with quantity/price/amount, subtotal, total, budget, eta, participants and issues. No delivery fee is charged. Response typing is stronger for MCP than REST, where several response bodies are dynamic dictionaries.
