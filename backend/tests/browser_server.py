"""One synthetic open restaurant for CI browser automation only."""

import os

if os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("ENVIRONMENT") == "production":
    raise SystemExit("CI only")

import uvicorn

from app.db import Dish, Restaurant, transaction

with transaction() as db:
    db.add(
        Restaurant(
            id="R001",
            name="Browser fixture",
            city="Mumbai",
            open_hours="00:00-00:00",
            is_open=True,
            rating=4.5,
            lat=19,
            lng=72,
            cuisine="Indian",
        )
    )
    db.flush()
    db.add(
        Dish(
            id="D0001",
            name="Browser test dish",
            restaurant_id="R001",
            price=100,
            rating=4,
            veg_type="veg",
            jain_friendly=True,
            spice_level=2,
            prep_minutes=10,
            allergens=[],
        )
    )
uvicorn.run("app.main:app", host="127.0.0.1", port=8000, access_log=False)
