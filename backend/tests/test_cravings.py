"""Exercise both the native function proposal and unavailable provider via real MCP."""

from types import SimpleNamespace

import pytest

from app.db import Dish, Restaurant, transaction

from .test_safety import messages

PROMPTS = [
    "kuch meeta and budget 500 rupee",
    "kuch meeta aur budget 500 rupee",
    "kuch meetha under 500",
    "मुझे पाँच सौ रुपये के अंदर कुछ मीठा चाहिए",
]


@pytest.fixture(scope="module")
def pune(server):
    with transaction() as db:
        db.add(
            Restaurant(
                id="R101",
                name="Example",
                city="Pune",
                is_open=True,
                open_hours="00:00-00:00",
                rating=4.5,
                cuisine="Indian",
                lat=18,
                lng=73,
            )
        )
        db.flush()
        for i, (name, price, diet, allergies, available) in enumerate(
            [
                ("Jeera Rice", 100, "veg", [], True),
                ("Gulab Jamun", 499, "veg", [], True),
                ("Rasmalai", 500, "veg", [], True),
                ("Fruit Custard", 250, "veg", [], False),
                ("Chocolate Brownie", 125, "egg", [], True),
                ("Peanut Chikki", 120, "veg", ["peanut"], True),
                ("Gulab Jamun (Large)", 501, "veg", [], True),
            ]
        ):
            db.add(
                Dish(
                    id=f"D10{i:02}",
                    name=name,
                    price=price,
                    restaurant_id="R101",
                    rating=4.9,
                    available=available,
                    jain_friendly=False,
                    veg_type=diet,
                    spice_level=0,
                    prep_minutes=10,
                    allergens=allergies,
                )
            )


@pytest.mark.parametrize("outcome", ["disabled", "model", "timeout"])
def test_sweet_constraints_reach_mcp(http, user, monkeypatch, pune, outcome):
    from google.genai.models import AsyncModels
    from mcp import ClientSession

    original = ClientSession.call_tool
    requests = []

    async def capture(self, name, args, **kwargs):
        requests.append((name, args))
        return await original(self, name, args, **kwargs)

    monkeypatch.setattr(ClientSession, "call_tool", capture)

    async def proposal(*args, **kwargs):
        if outcome == "timeout":
            raise TimeoutError
        call = SimpleNamespace(
            name="plan_food_request",
            args={"action": "search", "courses": ["dessert"], "budget": 500},
        )
        return SimpleNamespace(usage_metadata=None, function_calls=[call])

    monkeypatch.setattr(AsyncModels, "generate_content", proposal)
    monkeypatch.setenv("GEMINI_API_KEY", "" if outcome == "disabled" else "fixture")
    monkeypatch.setenv("GEMINI_MODEL", "fixture")
    h = user(city="Pune", diet="veg", allergens=["peanuts"])

    def cart():
        return http.get("/api/cart", headers=h).json()

    before = cart()
    for text in PROMPTS:
        requests.clear()
        http.post(
            "/api/chat", headers=h, json={"message": "reset", "reset": True}
        ).raise_for_status()
        events = messages(http, h, text)
        maximum = 499 if "under" in text else 500
        assert len(requests) == 1 and requests[0][0] == "search_restaurants"
        assert "dessert" in requests[0][1]["tags"] and requests[0][1]["budget"] == maximum
        assert [e["status"] for e in events if e["type"] == "tool"] == ["running", "done"]
        assert (
            events[-1]["provider"]
            == dict(disabled="local", timeout="local-fallback", model="gemini")[outcome]
        )
        choices = next(e for e in events if e["type"] == "choices")
        assert choices["heading"] in ["मीठे विकल्प", "Kuch meetha"]
        assert {d["name"] for d in choices["data"]} == (
            {"Gulab Jamun", "Rasmalai"} if maximum == 500 else {"Gulab Jamun"}
        )
        assert cart() == before


def test_followup_changes(http, user, pune):
    h = user(city="Pune", allergens=["peanut"])

    def ask(s):
        return messages(http, h, s)

    def data(s):
        return next(e["data"] for e in ask(s) if e["type"] == "choices")

    pair = data("something sweet under 501")
    assert len(pair) == 2
    assert data("dusra dikhao")[0]["dish_id"] == pair[1]["dish_id"]
    assert (
        next(e["data"]["total"] for e in ask("pehla add karo") if e["type"] == "cart")
        == pair[1]["price"]
    )
    assert any(e.get("code") == "BUDGET_EXCEEDED" for e in ask("do kar do"))
    assert all("sweet" not in d["tags"] for d in data("meetha nahi, rice dikhao"))


def test_later_chat_limits_block_existing_receipt_and_schedule(user, http):
    from app.db import now

    h = user()

    def post(path, **data):
        return http.post("/api/" + path, headers=h, json=data).json()

    post("cart", dish_id="D0001")
    proof = post("orders/preview")["confirmation_id"]
    messages(http, h, "vegetarian below 100")
    assert post("orders", confirmation_id=proof)["code"] == "BUDGET_EXCEEDED"
    assert post("schedules", due=now() + 600)["code"] == "BUDGET_EXCEEDED"
    assert http.get("/api/orders", headers=h).json() == []


def test_new_topic_and_comparison(http, user, pune):
    h = user(city="Pune", diet="nonveg")

    def ask(text):
        return messages(http, h, text)

    ask("sweet under 500")
    narrowed = ask("chocolate wala")
    assert [d["name"] for e in narrowed if e["type"] == "choices" for d in e["data"]] == [
        "Chocolate Brownie"
    ]
    assert not any(e["type"] == "choices" for e in ask("isse sasta"))
    assert any(e["type"] == "choices" and e["data"][0]["name"] == "Jeera Rice" for e in ask("rice"))
    assert any(e["type"] == "comparison" for e in ask("compare sweet dishes"))


def test_requested_followups(http, user):
    h = user()

    def ask(text):
        return messages(http, h, text)

    def cart():
        return http.get("/api/cart", headers=h).json()

    ask("paneer")
    ask("add first")
    assert cart()["total"] == 100
    ask("Do kar do")
    assert cart()["total"] == 200
    for text in ["Haan lekin quantity change karo", "Abhi order mat karna"]:
        ask("preview")
        events = ask(text)
        if "quantity" in text:
            assert any("quantity" in e.get("text", "").lower() and "?" in e["text"] for e in events)
        ask("haan")
        assert cart()["total"] == 200 and not http.get("/api/orders", headers=h).json()
    ask("remove dragonfruit")
    assert cart()["total"] == 200
    ask("Paneer hata do")
    assert not cart()["items"]


def test_requested_searches(http, user, pune):
    h = user(city="Pune")

    def cards(text):
        return next(e["data"] for e in messages(http, h, text) if e["type"] == "choices")

    sweets = cards("meetha dikhao")
    assert all("sweet" in d["tags"] for d in sweets)
    assert all("sweet" not in d["tags"] for d in cards("Meetha nahi chahiye"))
    assert all("peanut" not in d["allergens"] for d in cards("Peanuts bilkul nahi"))
    assert not http.get("/api/cart", headers=h).json()["items"]
    h = user()
    http.post("/api/cart", headers=h, json={"dish_id": "D0001"}).raise_for_status()
    cheaper = cards("Isse sasta kuch dikhao")
    assert cheaper and all(d["price"] < 100 for d in cheaper)
    assert http.get("/api/cart", headers=h).json()["total"] == 100


@pytest.mark.parametrize("diet", ["veg", "jain", "eggetarian", "nonveg"])
def test_evaluator_identity_contract(http, diet):
    info = dict(city="Pune", diet=diet, allergens=["peanuts"], budget=500)
    responses = [
        http.post("/api/eval/token", json=info).raise_for_status().json() for _ in range(2)
    ]
    assert all(list(r) == ["token"] for r in responses)
    identities = []
    for r in responses:
        headers = {"Authorization": "Bearer " + r["token"]}
        assert http.get("/api/me", headers=headers).json()["profile"]["diet"] == diet
        identities.append(http.get("/api/cart", headers=headers).json()["cart_id"])
        assert http.get("/api/orders", headers=headers).json() == []
    assert len(set(identities)) == 2
