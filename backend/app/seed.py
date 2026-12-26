"""Validate the entire input before opening a write transaction."""

import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select

from .db import ROOT, Dish, Restaurant, transaction


class Row(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    name: str = Field(min_length=1)
    rating: float = Field(ge=0, le=5)


class Kitchen(Row):
    id: str = Field(pattern=r"^R\d{3}$")
    city: str
    cuisine: str
    description: str
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)
    open_hours: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d-([01]\d|2[0-3]):[0-5]\d$")
    is_open: bool
    price_band: int = Field(ge=1, le=4)


class Food(Row):
    id: str = Field(pattern=r"^D\d{4}$")
    restaurant_id: str
    price: int = Field(gt=0)
    veg_type: Literal["veg", "egg", "nonveg"]
    jain_friendly: bool
    spice_level: int = Field(ge=0, le=5)
    allergens: list[Literal["dairy", "gluten", "soy", "peanut", "tree_nut", "egg", "shellfish"]]
    prep_minutes: int = Field(gt=0)


def read(name, schema, n):
    data = [
        schema.model_validate(x)
        for x in json.loads((ROOT / "data/raw" / name).read_text(encoding="utf8"))
    ]
    if len(data) != n or len({x.id for x in data}) != n:
        raise ValueError("Count or duplicate error")
    return data


def seed():
    restaurants = read("restaurants.json", Kitchen, 120)
    dishes = read("dishes.json", Food, 3000)
    if len({r.city for r in restaurants}) != 6 or any(
        sum(d.restaurant_id == r.id for d in dishes) != 25 for r in restaurants
    ):
        raise ValueError("Relationship error")
    with transaction() as db:
        for model, rows in [(Restaurant, restaurants), (Dish, dishes)]:
            existing = {o.id: o for o in db.scalars(select(model))}
            for row in rows:
                if row.id in existing:
                    for k, v in row.model_dump().items():
                        setattr(existing[row.id], k, v)
                else:
                    db.add(model(**row.model_dump()))
            db.flush()
            if db.scalar(select(func.count()).select_from(model)) != len(rows):
                raise ValueError("Unexpected database counts")
    print("Verified 120 restaurants and 3000 dishes. Transaction committed.")


if __name__ == "__main__":
    try:
        seed()
    except Exception as exc:
        raise SystemExit(f"Import failed ({type(exc).__name__}). No changes committed.") from None
