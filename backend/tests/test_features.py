from types import SimpleNamespace

import pytest

from app.catalog import context, weather_cache
from app.db import STEP, Cart, Purchase, Schedule, now, transaction
from app.planner import local
from app.worker import tick


def test_schedule_and_simulate(http, user):
    h = user()
    http.post("/api/cart", headers=h, json={"dish_id": "D0001"})
    assert http.post("/api/schedules", json={"due": now() + 100}, headers=h).is_success
    with transaction() as db:
        job = db.query(Schedule).first()
        job.due = now() - 1
    tick()
    data = http.get("/api/schedules", headers=h).json()[0]["result"]
    assert data["total"] == 100
    assert not http.get("/api/orders", headers=h).json()
    order = http.post(
        "/api/orders", headers=h, json={"confirmation_id": data["confirmation_id"]}
    ).json()
    with transaction() as db:
        db.get(Purchase, order["order_id"]).updated = now() - 5 * STEP
    tick()
    o = http.get("/api/orders", headers=h).json()[0]
    assert o["status"] == "DELIVERED" and len(o["history"]) == 5
    assert http.post("/api/orders/" + o["order_id"] + "/cancel", headers=h).status_code == 409
    assert http.get("/api/memory", headers=h).json()["name"]
    assert (
        http.post(
            "/api/cart", headers=h, json={"operation": "repeat", "order_id": o["order_id"]}
        ).json()["total"]
        == 100
    )
    http.delete("/api/memory", headers=h)
    assert not http.get("/api/memory", headers=h).json()["name"]


def test_favorite_isolation(http, user):
    a, b = user(), user()
    for item in ["R001", "D0001"]:
        assert http.post("/api/favorites/" + item, headers=a).json()["saved"]
    assert len(http.get("/api/favorites", headers=a).json()) == 2
    assert http.get("/api/favorites", headers=b).json() == []
    assert not http.post("/api/favorites/D0001", headers=a).json()["saved"]


def test_conflict_and_meal(http, user):
    h = user(allergens=["peanut"])

    def search(**kw):
        return http.post("/api/restaurants/search", headers=h, json=kw).json()

    assert search(max_eta=5, budget=150)["alternatives"]["min_eta"] == 10
    assert search(courses=["starter", "main"], quantity=2, budget=340)["meals"][0]["total"] == 340
    assert search(courses=["starter", "main"], quantity=2, budget=339)["meals"] == []
    assert http.post("/api/restaurants/search", headers=h, json={"lat": 111}).status_code == 422
    assert not search(city="Delhi")["count"]


def test_expired_group(http, user):
    a, b = user(), user()
    g = http.post("/api/groups", headers=a, json={"budget": 120}).json()
    with transaction() as db:
        db.get(Cart, g["group"]).expires = 0
    assert http.post("/api/groups/join", headers=b, json={"invite": g["invite"]}).status_code == 409


def test_weather(monkeypatch):
    monkeypatch.setenv("WEATHER_ENABLED", "true")
    import httpx

    def down(*a, **k):
        raise httpx.ConnectError("offline")

    monkeypatch.setattr(httpx, "get", down)
    weather_cache.clear()
    with transaction() as db:
        meal, weather = context(db, SimpleNamespace(city="Mumbai"))
        assert weather is None and meal in ["breakfast", "lunch", "snacks", "dinner", "late night"]


@pytest.mark.parametrize(
    "text,k,v",
    [
        ("300 ke andar kuch spicy veg order karo", "budget", 300),
        ("do paneer roll add karo", "quantity", 2),
        ("peanuts nahi chahiye", "allergens", ["peanut"]),
        ("thoda kam spicy wala dikhao", "max_spice", 2),
        ("isko do kar do", "action", "set"),
        ("mera order kaha tak aaya", "action", "track"),
        ("under 300 in 30 minutes", "budget", 299),
        ("within 15 minutes", "quantity", 1),
    ],
)
def test_language(text, k, v):
    assert getattr(local(text), k) == v


def test_branch_number_is_not_quantity():
    assert local("Order from Example Cafe 7").quantity == 1
    assert local("add 2 paneer rolls under 300").quantity == 2
