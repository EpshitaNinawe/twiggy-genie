"""Exercise the exact HTTP contract with a fresh evaluator."""

import asyncio, httpx, os
from app.client import connect


async def check(root):
    async with httpx.AsyncClient(base_url=root, trust_env=False) as http:
        print((await http.get("/ready")).json())
        r = await http.post(
            "/api/eval/token",
            json=dict(diet="veg", allergens=["peanuts"], city="Mumbai", budget=500),
        )
        r.raise_for_status()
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


if __name__ == "__main__":
    asyncio.run(check(os.getenv("TEST_BASE", "http://127.0.0.1:8000")))
