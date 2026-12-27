import json
from concurrent.futures import ThreadPoolExecutor

from app.commerce import digest
from app.db import Session, User, transaction


def messages(http, h, text):
    response = http.post("/api/chat", headers=h, json={"message": text})
    response.raise_for_status()
    return [json.loads(line) for line in response.text.splitlines()]


def test_chat_rate_limit(http, user, monkeypatch):
    from app import main

    h = user()
    minute = main.now() // 60
    monkeypatch.setattr(main, "now", lambda: minute * 60)
    # Invalid payloads count too, without invoking the agent for each request.
    for _ in range(89):
        assert http.post("/api/chat", headers=h, json={}).status_code == 422
    assert messages(http, h, "show my cart")[-1]["success"]
    blocked = http.post("/api/chat", headers=h, json={"message": "haan confirm"})
    assert blocked.status_code == 429 and blocked.json()["code"] == "RATE_LIMIT"
    assert http.get("/api/orders", headers=h).json() == []
    minute += 1
    assert messages(http, h, "show my cart")[-1]["success"]


def test_cross_channel_limits(http, user):
    h = user(diet="nonveg")
    messages(http, h, "vegetarian under 100, no peanuts")
    for did, code in [
        ("D0001", "BUDGET_EXCEEDED"),
        ("D0002", "DIET_CONFLICT"),
        ("D0004", "ALLERGEN_CONFLICT"),
    ]:
        assert http.post("/api/cart", headers=h, json={"dish_id": did}).json()["code"] == code
    http.post("/api/chat", headers=h, json={"message": "reset", "reset": True})
    assert http.post("/api/cart", headers=h, json={"dish_id": "D0001"}).is_success
    messages(http, h, "under 90")
    assert http.post("/api/orders/preview", headers=h, json={}).json()["code"] == "BUDGET_EXCEEDED"


def test_parallel_group(http, user):
    a, b = user(), user()
    g = http.post("/api/groups", headers=a, json={"budget": 210}).json()
    http.post("/api/groups/join", headers=b, json={"invite": g["invite"]})
    url = "/api/cart?group=" + g["group"]
    with ThreadPoolExecutor(2) as pool:
        assert all(
            pool.map(
                lambda h: http.post(url, headers=h, json={"dish_id": "D0001"}).is_success, [a, b]
            )
        )
    cart = http.get(url, headers=b).json()
    assert cart["total"] == 200 and len(cart["items"]) == 2
    assert (
        http.post(url, headers=b, json={"dish_id": "D0001", "version": 0}).json()["code"]
        == "CART_CHANGED"
    )


def test_dashboard_access(http, user):
    h = user()
    with transaction() as db:
        s = db.get(Session, digest(h["Authorization"][7:]))
        db.get(User, s.owner).role = "admin"
    messages(http, h, "show my cart")
    data = http.get("/api/dashboard", headers=h).json()
    assert data["requests"] and data["calls"] and "address" not in str(data)


def test_chat_approval(http, user):
    h = user()
    http.post("/api/cart", headers=h, json={"dish_id": "D0005", "quantity": 11})
    messages(http, h, "preview")
    messages(http, h, "confirm?")
    assert not http.get("/api/orders", headers=h).json()
    preview = messages(http, h, "preview")
    assert "confirmation_id" not in str(preview)
    assert any(e["type"] == "warning" for e in messages(http, h, "haan confirm"))
    assert not http.get("/api/orders", headers=h).json()
    assert any(e["type"] == "order" for e in messages(http, h, "confirm"))


def test_sse_access(http, user):
    a, b = user(), user()
    group = http.post("/api/groups", headers=a, json={"budget": 400}).json()
    assert http.get("/api/events?group=" + group["group"], headers=b).status_code == 404
    with http.stream("GET", "/api/events", headers=a) as s:
        assert next(s.iter_lines()).startswith("data: ")
