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

## Relationships
```mermaid
erDiagram
 users ||--|| profiles : owns
 users ||--o{ sessions : authenticates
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
 D-->>W: Status updates via SSE handler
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
* Request restrictions tighten the active cart. Profile rules always apply. Group checks use every participant's diet and exclusions and the host's full cap. See [security](docs/SECURITY.md).
* The evaluation process reads private cases, provisions fresh identities and checks real HTTP/MCP outcomes. Only sanitized reports are publishable. A separate test harness can fix catalogue time in an isolated database schema.
* A single-origin Docker image serves React and the ASGI app. An alternative Compose topology proxies /api from Nginx to FastAPI and exposes MCP directly. Run private seeding outside public builds. Hosted deployment remains unverified.

See [decisions](docs/DECISIONS.md), [database](docs/DATABASE.md), [agent](docs/AGENT.md), [deployment](docs/DEPLOYMENT.md) and [feature evidence](docs/FEATURE_STATUS.md). Improve with distributed chat serialization, durable job alerts, precise coordinates, OAuth, stronger model validation and domain-reviewed evaluation grading.
