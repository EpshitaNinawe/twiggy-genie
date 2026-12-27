# Twiggy Genie architecture

## Components
```mermaid
flowchart LR
  Browser[React web app] -->|cookie + X-Twiggy| REST[FastAPI routes]
  Browser -->|POST chat| Chat[Session and stream adapter]
  Chat --> Planner[Bounded agent]
  Planner -->|intent schema| Gemini
  Planner --> Client[Python SDK client]
  Client -->|bearer| MCP[Streamable HTTP /mcp]
  External[External assistant] -->|bearer| MCP
  REST --> Service[service.run]
  MCP --> Service
  Service --> Catalog[catalog.py]
  Service --> Commerce[commerce.py]
  Catalog --> PG[(PostgreSQL)]
  Commerce --> PG
  Worker[Simulator] --> PG
  PG --> Events[Authenticated SSE snapshots]
  Events --> Browser
```

The web app and external assistants share an identity only when a browser user deliberately issues a token. Client state is advisory. A profile, cart, confirmation and order are always selected by the server. REST endpoints handle account settings and groups. The eight MCP functions and corresponding REST resources use one dispatcher and transaction boundary.

## Technology choices and trade-offs

React and TypeScript let the chat, menu and order views share typed state. TanStack Query caches server records and refetches on SSE notifications. FastAPI and Pydantic validate HTTP requests and typed tool arguments. The server authenticates browser cookies separately from one-hour opaque bearer tokens. Each POST /api/eval/token creates a new evaluator with its own profile and cart. A logged-in user can deliberately issue a bearer token for access to their own cart. The server only stores authentication token digests.

PostgreSQL transactions and row locks keep related cart, proof and order changes atomic under concurrent requests. SQLAlchemy's synchronous database work needs a bounded connection pool and thread capacity. Alembic versions the schema. Gemini proposes structured intent, and the agent applies deterministic rules for high-risk actions. This limits flexibility when requests are ambiguous. A single process simplifies same-origin cookies, streaming and tool access. Multiple replicas would require coordinated quotas, busy flags and worker scheduling. Free hosting can delay the first request or a reminder. See [implementation choices](docs/DECISIONS.md).

## Relationships
```mermaid
erDiagram
 users ||--|| profiles : owns
 users ||--o{ sessions : authenticates
 users ||--o{ conversations : owns
 conversations ||--o{ chat_turns : records
 users ||--o{ carts : hosts
 users ||--o{ members : joins
 carts ||--o{ members : admits
 users ||--o{ lines : contributes
 carts ||--o{ lines : holds
 restaurants ||--o{ dishes : offers
 dishes ||--o{ lines : selected
 users ||--o{ confirmations : requests
 carts ||--o{ confirmations : binds
 confirmations ||--o| purchases : authorizes
 users ||--o{ purchases : owns
 restaurants ||--o{ purchases : fulfills
 purchases ||--|{ items : contains
 dishes ||--o{ items : snapshots
 purchases ||--|{ transitions : records
 users ||--o{ favorites : saves
 users ||--o{ schedules : requests
 users ||--o{ events : generates
```

## From request to transaction
```mermaid
sequenceDiagram
 actor U as Customer
 participant W as Web
 participant A as Agent
 participant T as MCP
 participant S as Commerce
 participant D as Postgres
 U->>W: Sign in
 W->>S: POST /api/login
 S->>D: Check account and issue opaque session
 S-->>W: HttpOnly cookie
 W->>A: Natural language request
 A->>T: initialize and search_restaurants
 T->>S: Authenticated owner and validated filters
 S->>D: Fetch candidate rows
 S-->>A: Eligible cards via MCP
 A-->>W: Events and verified fields
 U->>W: Choose item and request preview
 W->>A: Explicit edit and preview turns
 A->>T: add_to_cart then preview_order
 T->>S: Validate, version and snapshot
 S->>D: Store proof digest
 A-->>W: Actual preview without model authority
 U->>W: Confirm
 A->>T: place_order with pending proof
 T->>S: Lock and revalidate
 opt Above 2000 INR
 S-->>A: New challenge via MCP
 A-->>W: Request distinct second approval
 U->>W: Confirm again
 A->>T: Same proof plus challenge
 T->>S: Verify nonce
 end
 S->>D: Consume, insert order and items, clear cart
 S-->>W: Order details and later SSE status updates
```

Each cart mutation locks the cart and compares a supplied version when present. Edits are provisional until basket validation succeeds. A single kitchen is derived from lines. Quantity is 1–20 per person per dish. Reductions and removals can help repair conflicts after preferences change. Confirmation verification checks ownership, freshness, exact representation and current restrictions. Challenge issuance commits separately without placing the order. Sibling proofs become stale when the successful transaction advances the cart version.

## Fulfillment
```mermaid
stateDiagram-v2
 [*] --> PLACED
 PLACED --> ACCEPTED
 ACCEPTED --> PREPARING
 PREPARING --> OUT_FOR_DELIVERY
 OUT_FOR_DELIVERY --> DELIVERED
 PLACED --> CANCELLED
 ACCEPTED --> CANCELLED
 CANCELLED --> [*]
 DELIVERED --> [*]
```

The worker takes due rows with FOR UPDATE SKIP LOCKED. Each transition adds the configured step to the prior timestamp. A late worker catches up independently of restart time. Real-time UI subscriptions refresh from snapshots every two seconds on change. A scheduled request creates only a short-lived preview for the saved version.

## Guardrails and limits
* Restaurant text is untrusted and description fields are withheld. The model sees a request and an allowlisted schema. A separate comparison stream may see generated numeric facts. No provider response can submit an order.
* An open restaurant must satisfy its boolean flag and IST schedule. City-only delivery uses the arithmetic mean of all restaurant coordinates in that city. A paired profile location overrides it. Travel minutes equal the ceiling of Haversine kilometres times 60 divided by 24. Maximum preparation allows parallel cooking. These are estimates.
* Search limits live in the authenticated session. An explicit cart edit or preview tightens persistent rules. Profile rules always apply. Group checks use every participant's diet and exclusions and the host's full cap. See [security](docs/SECURITY.md).
* The evaluation process reads private cases, provisions fresh identities and checks real HTTP/MCP outcomes. Only sanitized reports are publishable. A separate test harness can fix catalogue time in an isolated database schema.
* A single-origin Docker image serves React and the ASGI app. An alternative Compose topology proxies /api from Nginx to FastAPI and exposes MCP directly. Run private seeding outside public builds. [Public testing](docs/RELEASE.md) verified React assets, API, sessions, streaming and the MCP workflow on Render.

See [decisions](docs/DECISIONS.md), [database](docs/DATABASE.md), [agent](docs/AGENT.md), [deployment](docs/DEPLOYMENT.md) and [feature evidence](docs/FEATURE_STATUS.md). Improve with distributed chat serialization, durable job alerts, precise coordinates, OAuth, stronger model validation and domain-reviewed evaluation grading.

## Interpretation and matching

```mermaid
flowchart TD
    U[Text or edited voice transcript] --> L[Script detection and normalized spans]
    L --> P[Typed Plan]
    U --> G[Optional Gemini function]
    G --> V[Validate and reconcile]
    P --> V
    V --> A[Application action policy]
    A --> M[Authenticated MCP client]
    M --> S[Shared commerce service]
    S --> F[City, open hours, diet and allergen filters]
    D[Menu row and base name] --> T[Reviewed dish tags]
    T --> H[Category, exclusions, spice, price and ETA]
    F --> H
    H --> R[Rank eligible candidates]
    R --> C[Validate returned cards]
    C --> B[React cards and existing local artwork]
```

Session state holds limits, last results, references and an optional proof. The SDK bearer is short-lived and removed after a turn. Signup and login return an HttpOnly session cookie. The evaluator creates a separate user per request. Role-gated reports read only aggregate local summaries or manually imported events. One process owns the busy set and simulator. See [design trade-offs](docs/AGENT.md).

```mermaid
sequenceDiagram
    participant H as Diner
    participant A as Genie
    participant M as MCP
    participant D as PostgreSQL
    H->>A: Show or edit a meal
    A->>M: Search or explicit edit
    M->>D: Read or validate and commit
    H->>A: Preview
    A->>M: preview_order
    M->>D: Snapshot with expiring proof
    M-->>A: Details and proof
    A-->>H: Visible receipt
    H->>A: Explicit approval
    A->>M: place_order
    opt Above ₹2000
        M-->>A: One-use challenge
        A-->>H: Show amount again
        H->>A: Separate approval
        A->>M: Same proof and challenge
    end
    M->>D: Lock cart then proof, revalidate and consume atomically
    D-->>M: Committed order
    M-->>A: Order details
    A-->>H: Receipt and subsequent status through the web app
```

Host lock changes the shared version and prevents edits and joins. Item owners control contributions. The host alone reviews and places. After checkout the lock clears. Scheduled jobs validate the captured version and generate previews only. Existing local asset routing is independent of checkout. [The hosted deployment](docs/DEPLOYMENT.md) uses a single Render Free web service and a persistent Neon database.

## Browser and hosted boundaries

Each signed-in browser session can point to one active conversation. One user owns many conversations. Each conversation has ordered chat_turns keyed by conversation and position. The server saves each completed browser turn with the agent's reply and a compact list of display facts. The thread stores reusable filters, limits, quantities and dish choices. The client sends the current ID and revision with its next turn to reject stale tabs. The server checks ownership using the authenticated user on every operation. Reopening a chat discards pending confirmation capabilities. The UI renders old receipts as text. The session stays separate from the durable history and deletion cascades to saved turns.

The textarea and toolbar occupy separate rows. Chat consumes NDJSON, stops through AbortController and marks interrupted tool traces. Cart mutation responses update the matching TanStack Query entry. SSE compares cart versions and order and schedule summaries. The browser retires stale receipts and the server revalidates owner, version, TTL, challenge and consumption inside the purchase transaction. An unanchored quantity proposal can trigger clarification on model disagreement. Model output cannot authorize a write.

```mermaid
flowchart LR
    Browser -->|HTTPS and session cookie| Web[Render Free Docker service]
    Inspector -->|HTTPS Bearer /mcp| Web
    Web -->|Authenticated loopback /mcp| Web
    Web -->|PostgreSQL over TLS| PG[(Neon Free)]
    Web -->|Structured request| Gemini
    Workstation -->|Private first migration and seed| PG
```

This topology is running on [Render Free in Singapore](https://twiggy-genie-czdp.onrender.com) with a direct Neon connection using verified TLS. React assets and FastAPI share one origin. Only content-hashed assets receive the immutable cache policy. API responses remain private. Production disables interactive OpenAPI and checks the simulator every five seconds while awake. Local and hosted verification are recorded separately.
