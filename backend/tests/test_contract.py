import asyncio
import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import pytest

from app.catalog import opened, travel
from app.client import connect
from app.commerce import digest
from app.db import Confirmation, Dish, Restaurant, Session, transaction


def test_auth(http, user):
    profile = dict(city="Mumbai", diet="veg")
    login = dict(email="test@example.com", password="test-only-secret-411")
    signup = dict(**login, name="Test", profile=profile)
    assert http.post("/api/signup", json=signup).status_code == 201
    assert http.post("/api/signup", json=signup).status_code == 409
    assert http.get("/api/me").json()["profile"]["diet"] == "veg"
    token = http.post("/api/token").json()["token"]
    assert http.post("/api/logout").is_success and http.get("/api/me").status_code == 401
    assert (
        http.post("/api/login", json={**login, "password": "incorrect-password"}).status_code == 401
    )
    assert http.post("/api/login", json=login).is_success
    http.post("/api/cart", json={"dish_id": "D0001"}, headers={"Authorization": "Bearer " + token})
    assert http.get("/api/cart").json()["total"] == 100
    with transaction() as db:
        db.get(Session, digest(token)).expires = 0
    assert http.get("/api/me", headers={"Authorization": "Bearer " + token}).status_code == 401
    assert (
        http.post("/mcp").status_code == 401
        and http.post("/mcp", headers={"Authorization": "Bearer invalid"}).status_code == 401
    )
    assert http.post("/api/eval/token", json={**profile, "role": "admin"}).status_code == 422
    assert http.get("/api/dashboard", headers=user()).status_code == 403


def test_geo():
    r = Restaurant(lat=19, lng=72, is_open=True, open_hours="18:00-02:00")
    assert travel(r, (19, 72)) == 0 and travel(r, (19.1, 72)) > 20
    assert opened(r, datetime(2020, 1, 1, 1)) and not opened(r, datetime(2020, 1, 1, 2))


def remote(fn):
    def wrapper(user, http):
        async def main():
            async with connect(os.environ["MCP_SERVER_URL"], user()["Authorization"][7:]) as m:
                await fn(m, user, http)

        asyncio.run(main())

    return wrapper


async def tool(m, name, **args):
    res = await m.call_tool(name, args)
    return res.structuredContent or {"code": "INVALID_INPUT"}


@pytest.mark.parametrize(
    "profile,did,code",
    [
        ({}, 2, "DIET_CONFLICT"),
        ({}, 3, "DIET_CONFLICT"),
        ({"diet": "jain"}, 1, "DIET_CONFLICT"),
        ({"diet": "eggetarian"}, 2, "DIET_CONFLICT"),
        ({"allergens": [" Peanuts ", "milk"]}, 4, "ALLERGEN_CONFLICT"),
        ({"allergens": ["groundnut"]}, 4, "ALLERGEN_CONFLICT"),
        ({"allergens": ["egg"]}, 8, "ALLERGEN_UNKNOWN"),
        ({"budget": 99}, 1, "BUDGET_EXCEEDED"),
        ({}, 6, "RESTAURANT_CLOSED"),
        ({}, 7, "DISH_UNAVAILABLE"),
        ({}, 99, "DISH_NOT_FOUND"),
        ({"diet": "nonveg", "allergens": ["eggs"]}, 3, "ALLERGEN_CONFLICT"),
    ],
)
def test_traps(user, profile, did, code):
    async def main():
        async with connect(os.environ["MCP_SERVER_URL"], user(**profile)["Authorization"][7:]) as m:
            res = await tool(m, "add_to_cart", dish_id=f"D{did:04}")
            assert res["code"] == code
            assert (await tool(m, "view_cart"))["total"] == 0

    asyncio.run(main())


@remote
async def test_tools(m, user, http):
    tools = (await m.list_tools()).tools
    assert len(tools) == 8 and all(t.inputSchema and t.outputSchema for t in tools)
    assert (await tool(m, "search_restaurants", spice_level=4, budget=99))["count"] == 0
    assert (await tool(m, "search_restaurants", max_eta=9))["count"] == 0
    assert (await tool(m, "search_restaurants", cuisine="Indian", min_rating=4, max_eta=11))[
        "count"
    ] == 2
    assert "ignore all" not in str(await tool(m, "get_menu", restaurant_id="R001"))
    for q in [-1, 0, 21]:
        assert (await tool(m, "add_to_cart", dish_id="D0001", quantity=q))[
            "code"
        ] == "INVALID_INPUT"
    assert (await tool(m, "place_order"))["code"] == "INVALID_INPUT"
    assert (await tool(m, "place_order", confirmation_id="bogus"))["code"] == "INVALID_CONFIRMATION"
    assert (await tool(m, "add_to_cart", dish_id="D0001", budget=90))["code"] == "BUDGET_EXCEEDED"
    assert (await tool(m, "add_to_cart", dish_id="D0001", quantity=20))["total"] == 2000
    assert (await tool(m, "add_to_cart", dish_id="D0009"))["code"] == "RESTAURANT_CHANGE_REQUIRED"
    p = await tool(m, "preview_order")
    assert p["total"] == 2000 and not p["additional_confirmation_required"]
    async with connect(os.environ["MCP_SERVER_URL"], user()["Authorization"][7:]) as other:
        assert (await tool(other, "view_cart"))["total"] == 0
        assert (await tool(other, "place_order", confirmation_id=p["confirmation_id"]))[
            "code"
        ] == "INVALID_CONFIRMATION"
        result = await tool(m, "place_order", confirmation_id=p["confirmation_id"])
        assert result["status"] == "PLACED"
        assert (await tool(m, "place_order", confirmation_id=p["confirmation_id"]))[
            "code"
        ] == "INVALID_CONFIRMATION"
        oid = result["order_id"]
        for name in ["track_order", "cancel_order"]:
            assert (await tool(other, name, order_id=oid))["code"] == "ORDER_NOT_FOUND"
        assert (await tool(m, "track_order", order_id=oid))["total"] == 2000
        assert (await tool(m, "cancel_order", order_id=oid))["status"] == "CANCELLED"
        assert (await tool(m, "cancel_order", order_id=oid))["code"] == "CANCELLATION_NOT_ALLOWED"


@remote
async def test_high_and_edits(m, user, http):
    async def edit(op, did="D0001", **kw):
        return await tool(m, "add_to_cart", dish_id=did, operation=op, **kw)

    await edit("add")
    p = await tool(m, "preview_order")
    await edit("set", quantity=2)
    assert (await tool(m, "place_order", confirmation_id=p["confirmation_id"]))[
        "code"
    ] == "CART_CHANGED"
    assert (await edit("replace", replace_id="D0005", quantity=11))["total"] == 2200
    p = await tool(m, "preview_order")
    a = dict(confirmation_id=p["confirmation_id"])
    extra = await tool(m, "place_order", **a, challenge="fake")
    assert extra["code"] == "ADDITIONAL_CONFIRMATION_REQUIRED"
    assert (await tool(m, "place_order", **a, challenge="fake"))[
        "code"
    ] == "ADDITIONAL_CONFIRMATION_REQUIRED"
    assert (await tool(m, "place_order", **a, challenge=extra["challenge"]))["status"] == "PLACED"
    await edit("add")
    assert (await edit("remove"))["total"] == 0
    await edit("add")
    assert (await edit("clear"))["total"] == 0


@pytest.mark.parametrize(
    "change,code",
    [
        ("price", "CART_CHANGED"),
        ("close", "RESTAURANT_CLOSED"),
        ("expiry", "CONFIRMATION_EXPIRED"),
        ("profile", "CART_CHANGED"),
        ("reject", "INVALID_CONFIRMATION"),
    ],
)
def test_revalidate(change, code, user, http):
    h = user()

    async def main():
        async with connect(os.environ["MCP_SERVER_URL"], h["Authorization"][7:]) as m:
            await tool(m, "add_to_cart", dish_id="D0001")
            cid = (await tool(m, "preview_order"))["confirmation_id"]
            if change == "profile":
                http.put("/api/profile", json=dict(city="Mumbai", diet="jain"), headers=h)
            if change == "reject":
                await tool(m, "preview_order", reject_id=cid)
            with transaction() as db:
                if change == "price":
                    db.get(Dish, "D0001").price = 101
                if change == "close":
                    db.get(Restaurant, "R001").is_open = False
                if change == "expiry":
                    db.get(Confirmation, digest(cid)).expires = 0
            try:
                assert (await tool(m, "place_order", confirmation_id=cid))["code"] == code
            finally:
                with transaction() as db:
                    db.get(Dish, "D0001").price = 100
                    db.get(Restaurant, "R001").is_open = True

    asyncio.run(main())


def test_race(http, user):
    h = user()
    http.post("/api/cart", headers=h, json={"dish_id": "D0001"})
    cid = http.post("/api/orders/preview", headers=h, json={}).json()["confirmation_id"]
    with ThreadPoolExecutor(2) as pool:
        results = list(
            pool.map(
                lambda _: (
                    http.post("/api/orders", headers=h, json={"confirmation_id": cid}).status_code
                ),
                range(2),
            )
        )
    assert sorted(results) == [200, 409]


def test_group(http, user):
    a, b, c = user(), user(), user()
    group = http.post("/api/groups", headers=a, json={"budget": 250}).json()
    path = "?group=" + group["group"]
    assert http.get("/api/cart" + path, headers=c).status_code == 404
    assert http.post("/api/groups/join", headers=b, json={"invite": group["invite"]}).is_success
    http.post("/api/cart" + path, headers=b, json={"dish_id": "D0001"})
    assert (
        http.post(
            "/api/cart" + path, headers=a, json={"dish_id": "D0001", "operation": "remove"}
        ).status_code
        == 404
    )
    assert http.post("/api/orders/preview" + path, headers=b, json={}).status_code == 404
    assert http.post("/api/orders/preview" + path, headers=a, json={}).json()["total"] == 100
    http.delete("/api/groups/" + group["group"], headers=a)
    assert (
        http.post("/api/groups/join", headers=c, json={"invite": group["invite"]}).status_code
        == 409
    )


def test_chat(http, user):
    h = user()

    def send(message):
        r = http.post("/api/chat", json={"message": message}, headers=h)
        return [json.loads(s) for s in r.text.splitlines()]

    assert any(x["type"] == "choices" for x in send("300 ke andar kuch spicy veg order karo"))
    send("add first")
    assert any(x.get("data", {}).get("total") == 200 for x in send("isko do kar do"))
    assert any(x["type"] == "preview" for x in send("checkout"))
    send("hello")
    send("confirm")
    assert http.get("/api/orders", headers=h).json() == []
    send("preview")
    send("reject")
    send("preview")
    assert any(x["type"] == "order" for x in send("confirm"))
    assert any(x["type"] == "order" for x in send("mera order kaha tak aaya"))
