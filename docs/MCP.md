# Connecting assistants

Use Streamable HTTP at `https://twiggy-genie-czdp.onrender.com/mcp` for the public service or http://127.0.0.1:8000/mcp for local testing. Configure Authorization with a Bearer token for initialization, discovery and subsequent requests.

From backend, with the virtual environment active, `python smoke.py` creates an evaluator, checks readiness and negotiates a session, then checks eight schemas and reads real responses. Set TEST_BASE to your HTTPS origin to exercise deployment. Set TEST_ORDER to simulated to add a full simulated order, rejection, replay, tracking and cancellation to smoke.py. Run `python -m pytest tests/test_contract.py` for write operations in a separate test database.

See [external assistant setup](../README.md#connect-an-external-ai-assistant) for account restrictions, token handling and client-specific steps. The public server was tested with the SDK and Inspector. The four third-party client setups are based on documentation.

### Fresh evaluator in PowerShell
```powershell
$payload = @{diet='veg'; allergens=@('peanuts'); city='Mumbai'; budget=500} | ConvertTo-Json
$origin = 'https://twiggy-genie-czdp.onrender.com' # Use http://127.0.0.1:8000 for a local evaluator.
$auth = Invoke-RestMethod -Method Post -Uri "$origin/api/eval/token" -ContentType application/json -Body $payload
$headers = @{Authorization="Bearer $($auth.token)"}
```
The response has exactly one token field. Do not print or save it. This identity has no relationship to your browser account. To continue a web cart, sign in and use Preferences → Create access token. Copy it directly to a trusted client's private credential field. It lasts one hour. Sign out separately from the browser.

|Tool|Arguments and intent|
|---|---|
|search_restaurants|Optional search fields in API.md. Match open same-city restaurants with a qualifying dish.|
|get_menu|restaurant_id such as R001. Inspect eligible and available separately.|
|add_to_cart|dish_id and quantity defaulting to one. operation can be add, increase, decrease, set, remove, replace with replace_id, clear or repeat with order_id. Optional version rejects stale views. restrict tightens active limits. reset_empty clears limits only on an empty cart.|
|view_cart|No required arguments. memory=true also includes sanitized past item snapshots.|
|preview_order|Optional diet, allergens, budget and max_eta. Returns exact proof, total, expiry and high-value flag. reject_id revokes an unwanted preview.|
|place_order|confirmation_id. If challenged, wait for distinct human approval, then repeat with the same ID and the returned challenge.|
|track_order|order_id or latest owned order|
|cancel_order|Required order_id. Placed and accepted only.|

Inspect structuredContent.ok and code, plus SDK isError for protocol/schema failures. Inputs are flat. Search alone has no write effects. External hosts must carry order-specific limits into edits and preview. Stored profile limits always apply. Display the actual preview and obtain human approval. A confirmation ID proves validated state. It cannot prove that an arbitrary remote client showed a human the preview.

### Optional inspection
Run `npx @modelcontextprotocol/inspector` from a trusted computer. Use the local UI URL supplied by the process. Choose Streamable HTTP, enter your URL and set the Authorization header privately. Connect and use List Tools. Prefer the Inspector proxy or Python client. Direct browsers with a different Origin are rejected. The same remote URL and header are suitable only for client versions that allow custom bearer headers and the negotiated protocol. OAuth-only clients need a separate authorization server and discovery endpoints. The student verified local Inspector authentication, discovery and search. On 27 December the public Inspector CLI listed all eight tools and called search_restaurants at `https://twiggy-genie-czdp.onrender.com/mcp`. The Python SDK completed a simulated purchase and cancellation on that endpoint. Named third-party assistants remain unverified. See the [Inspector project](https://github.com/modelcontextprotocol/inspector).

### Search and consent example

For a fresh evaluator, pass the token as a private Authorization Bearer header to the official SDK. Calling search_restaurants with `{"tags":["dessert","sweet"],"budget":500,"exclude":["chocolate"]}` returns structuredContent containing ok, restaurants with matches, effective filters and count. An empty matching set is valid. Example follow-up call sequence in backend/tests/test_contract.py uses actual returned IDs. backend/app/mcp_server.py defines the eight input surfaces, schemas.py defines Result, service.py dispatches to catalog.py and commerce.py. Missing auth returns HTTP 401. Missing tools or malformed RPC arguments may return SDK errors. Business denials such as DIET_CONFLICT or CART_CHANGED return ok false. For extra confirmation wait for human approval before sending the challenge.
