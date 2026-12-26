# PostgreSQL guide
From backend run `alembic upgrade head`, `python -m app.seed`, then `alembic check`. The initial migration is 0e630f3b99cd. The engine reads the root .env through python-dotenv. Use a private database per environment. Back up before real deployments and rehearse restoration in a new database. Never run a downgrade on a shared database without a recovery plan.

The root ER diagram covers checkout. The following tables complete it.

|Table|Key / link|Purpose|
|---|---|---|
|users, profiles|user id shared, unique nullable email|Profile can change independently of historical purchases. Evaluators have no login password.|
|sessions|token digest → user|Expiry, token kind and per-session plan state|
|restaurants, dishes|official strings, indexed restaurant FK|Preserve IDs, prices and source fields. See DATASET_ANALYSIS.|
|carts|unique owner plus shared flag|One private cart and at most one hosted group. Version changes invalidate previews.|
|members|cart + owner|Explicit invitation-based participation|
|lines|cart + owner + dish|Different people can order the same dish. Quantity 1–20.|
|confirmations|digest → owner, cart|JSON snapshot, version, expiry, consumption and optional challenge digest|
|purchases|unique confirmation, indexed owner and restaurant|Frozen delivery destination, amount, ETA and current state|
|items|order + dish links|Full historical line JSON with price, diet, name, contributor and quantity|
|transitions|order + status|A state can be entered once.|
|favorites|owner + official target|Polymorphic target checked through the API|
|schedules|owner, indexed due|Cart version and resulting preview or safe failure code|
|events|owner|Activity, rejection and execution metrics. Optional imported evaluation summaries.|

All dates are integer Unix seconds. Price arithmetic is exact in whole rupees. Time fields need widening before 2038. JSON stores small immutable snapshots and arrays. No vector index is needed. Generate new revisions with `alembic revision --autogenerate -m change`, inspect both directions and test against a fresh database.

Isolation tests create twiggy_test on a local cluster using a role with create-database rights. They create a random schema and drop only that schema. The private dinner harness expects this database to exist. Do not use production credentials for tests.
