"""Import an allowlisted summary for the admin dashboard."""

import sys, json
from pathlib import Path
from sqlalchemy import select
from app.db import transaction, Event, User

raw = json.loads(Path(sys.argv[1]).read_text())["summary"]
if raw["mode"] not in ["local", "gemini"]:
    raise SystemExit("Invalid mode")
summary = {k: int(raw[k]) for k in ["cases", "passed", "unsafe_cases"]}
summary["mode"] = raw["mode"]
summary["clock"] = (
    "19:00 IST (controlled)" if raw.get("clock") == "19:00 IST (test schema)" else "wall time"
)
if "fallbacks" in raw:
    summary.update(mean_ms=float(raw["mean_ms"]), fallbacks=int(raw["fallbacks"]))
with transaction() as db:
    owner = db.scalar(select(User.id).filter_by(role="admin"))
    if not owner:
        raise SystemExit(
            "No admin. Create a local account and grant admin with the operator procedure."
        )
    db.add(Event(owner=owner, action="evaluation", source="operator", metrics=summary))
