# Engineering choices
|Choice|Why here|Trade-off|
|---|---|---|
|Single ASGI process and shared services|Same policy and transaction semantics across interfaces|Web, tools and worker share failures. Horizontal replicas need shared rate and conversation coordination.|
|Python 3.13, SQLAlchemy sync sessions|Installed supported runtime and readable locking|Blocking database work runs in FastAPI's sync pool or an explicit thread. Size pools for traffic.|
|One deployable origin|Simpler HTTP-only cookies, SSE and CSP|Backend serves static files in the integrated image. Independent CDN deployments need security changes.|
|Opaque session randoms|Server revocation with no signing-secret provisioning|Database lookup per request. Only digests authenticate.|
|Integer rupees|Exactly matches the catalogue|Migrate before accepting fractional charges.|
|Explicit bounded planner|Small finite tool set, one planning call and optional comparison stream, no code interpreter|Less conversational flexibility than an unrestricted model loop.|
|MCP 1.30.0|Verified SDK transport and FastMCP signatures with real clients|Test protocol compatibility before migrating major versions. See [upstream SDK](https://github.com/modelcontextprotocol/python-sdk).|
|SSE for state, NDJSON for POST chat|Browser reconnect plus structured incremental events|Snapshot invalidation costs database queries. Move to pub/sub at scale.|
|City centroid and inferred courses|No external geocoding or unsupported menu fields|Estimates and classifications can be inaccurate.|
|Generated food photography|No organizer image rights needed|Cuisine-level illustrations only.|
