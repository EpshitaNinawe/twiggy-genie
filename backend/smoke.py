"""Exercise the exact HTTP contract with a fresh evaluator."""

import asyncio
import os
from urllib.parse import urlsplit

import httpx

from app.client import connect


async def check(root):
    target = urlsplit(root)
    assert target.scheme == "https" or target.hostname in ("localhost", "127.0.0.1")
    assert not target.username and not target.query and not target.fragment and not target.path
    async with httpx.AsyncClient(base_url=root, trust_env=False, timeout=100) as http:
        ready = (await http.get("/ready")).raise_for_status().json()
        assert ready["counts"] == [120, 3000]
        print(ready)
        assert (await http.post("/mcp")).status_code == 401
        r = await http.post(
            "/api/eval/token",
            json=dict(diet="veg", allergens=["peanuts"], city="Mumbai", budget=500),
        )
        r.raise_for_status()
        assert list(r.json()) == ["token"]
        async with connect(root + "/mcp", r.json()["token"]) as mcp:
            tools = (await mcp.list_tools()).tools
            print([t.name for t in tools])
            assert len(tools) == 8 and all(t.inputSchema and t.outputSchema for t in tools)
            for name, args in [
                ("view_cart", {}),
                ("get_menu", dict(restaurant_id="R001")),
                ("search_restaurants", {}),
            ]:
                out = await mcp.call_tool(name, args)
                d = out.structuredContent or {}
                print(name, d.get("ok"), d.get("code"), d.get("count"))
                assert d.get("ok")
            if os.getenv("TEST_ORDER") != "simulated":
                return

            async def call(name, **kwargs):
                out = await mcp.call_tool(name, kwargs)
                return out.structuredContent or {}

            dish = d["restaurants"][0]["matches"][0]
            did = dish["dish_id"]
            menu = await call("get_menu", restaurant_id=dish["restaurant_id"])
            assert any(x["dish_id"] == did and x["eligible"] for x in menu["dishes"])
            assert not (await call("add_to_cart", dish_id=did, budget=0))["ok"]
            assert (await call("add_to_cart", dish_id=did))["ok"]
            assert (await call("view_cart"))["total"] == dish["price"]
            first = (await call("preview_order"))["confirmation_id"]
            assert (await call("preview_order", reject_id=first))["ok"]
            assert not (await call("place_order", confirmation_id=first))["ok"]
            preview = await call("preview_order")
            assert preview["total"] == dish["price"] <= 500
            assert preview["items"][0]["dish_id"] == did
            # Explicit opt-in above is approval for one simulated test order.
            proof = preview["confirmation_id"]
            order = await call("place_order", confirmation_id=proof)
            assert order["status"] == "PLACED"
            assert not (await call("place_order", confirmation_id=proof))["ok"]
            oid = order["order_id"]
            assert (await call("track_order", order_id=oid))["total"] == preview["total"]
            assert (await call("cancel_order", order_id=oid))["status"] == "CANCELLED"
            print("Eight tools, budget block, rejection, approval, replay and cancellation passed.")


if __name__ == "__main__":
    asyncio.run(check(os.getenv("TEST_BASE", "http://127.0.0.1:8000")))
