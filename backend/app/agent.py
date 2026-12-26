"""Bounded orchestration over an authenticated remote MCP session."""

import re
from collections import Counter
from datetime import datetime
from zoneinfo import ZoneInfo

from .comparison import compare
from .planner import interpret

APPROVE = {
    "confirm",
    "yes, confirm",
    "place it",
    "confirm order now",
    "haan confirm",
    "haan order karo",
    "हाँ पुष्टि करें",
}
REJECT = {"reject", "no", "no thanks", "nahi", "nahi karo", "cancel preview", "नहीं"}


def stricter(state, p):
    limits = state.setdefault("limits", {})
    for k in ["budget", "max_eta"]:
        n = getattr(p, k)
        if n is not None:
            limits[k] = min(n, limits.get(k, n))
    limits["allergens"] = sorted(set(limits.get("allergens", []) + p.allergens))
    diets = ["jain", "veg", "eggetarian", "nonveg"]
    if p.diet:
        limits["diet"] = min(p.diet, limits.get("diet", "nonveg"), key=diets.index)
    return limits


async def respond(text, state, session, send, metrics):
    async def call(name, **args):
        if metrics["calls"] >= 7:
            raise RuntimeError
        metrics["calls"] += 1
        send("tool", name=name, status="running")
        result = await session.call_tool(name, args)
        data = {k: v for k, v in (result.structuredContent or {}).items() if v is not None}
        ok = data.get("ok", False)
        send("tool", name=name, status="done" if ok else "blocked", code=data.get("code"))
        if not ok and not data.get("challenge"):
            metrics["success"] = False
            raise Blocked(data.get("code", "INVALID_INPUT"))
        return data

    t = text.lower().strip(" .!")
    pending = state.pop("pending", None)
    if t == "/reset":
        if pending:
            try:
                await call("preview_order", reject_id=pending["confirmation_id"])
            except Blocked:
                pass
        await call("add_to_cart", operation="reset_empty")
        state.clear()
        return "New conversation started."
    if pending and t in APPROVE:
        result = await call("place_order", **pending)
        if result.get("challenge"):
            state["pending"] = dict(pending, challenge=result["challenge"])
            send("warning", total=result["total"])
            return f"High-value order of ₹{result['total']}. Confirm a second time to place it."
        state.clear()
        send("order", data=result)
        return "Order placed. Track it here."
    if pending:
        try:
            await call("preview_order", reject_id=pending["confirmation_id"])
        except Blocked as exc:
            if str(exc) not in ("CART_CHANGED", "INVALID_CONFIRMATION", "CONFIRMATION_EXPIRED"):
                raise
    if t in REJECT:
        return "No order was placed. Your cart is unchanged."
    if t in APPROVE:
        return "Please ask for a fresh preview before confirming."
    if re.fullmatch(r"(?:cancel (?:my |the )?order|order cancel karo|mera order cancel karo)", t):
        o = await call("track_order")
        send("order", data=await call("cancel_order", order_id=o["order_id"]))
        return "Order cancelled."
    p = await interpret(text, metrics)
    action = p.action
    limits = stricter(state, p)
    if p.diet or p.allergens or p.budget is not None or p.max_eta:
        await call("add_to_cart", operation="restrict", **limits)
    if action not in ("add", "replace"):
        state.pop("replace", None)
    state["people"] = p.people
    if action == "clarify":
        return "What dish, cuisine or budget would you like?"
    if action == "track":
        o = await call("track_order")
        send("order", data=o)
        return "Order status · " + o["status"].replace("_", " ").lower()
    if action == "preview":
        try:
            result = await call("preview_order", **limits)
        except Blocked as exc:
            if str(exc) not in (
                "DISH_UNAVAILABLE",
                "RESTAURANT_CLOSED",
                "BUDGET_EXCEEDED",
                "DIET_CONFLICT",
                "ALLERGEN_CONFLICT",
            ):
                raise
            current = await call("view_cart")
            old = next((i for i in current["items"] if not i["eligible"]), current["items"][0])
            alternatives = await call("search_restaurants", **limits, sort="price", limit=3)
            choices = [r["matches"][0] for r in alternatives["restaurants"]]
            if not choices:
                return "Checkout blocked. No eligible alternative is currently open."
            state.update(choices=choices, quantity=1)
            if str(exc) != "RESTAURANT_CLOSED":
                state["replace"] = old["dish_id"]
            send("choices", data=choices, limits=limits)
            return f"{old['name']} was ₹{old['price']}. Review these options. Clear the cart before switching restaurants, then add a choice and preview again."
        state["pending"] = {"confirmation_id": result.pop("confirmation_id")}
        send("preview", data=result)
        return "Review the items and delivery details. Confirm to place this order or reject to keep shopping."
    if action in ["cart", "set", "remove", "replace", "repeat", "add"] or p.sort == "price":
        cart = await call("view_cart", memory=action == "repeat")
        items = cart["items"]
        if action == "cart":
            send("cart", data=cart)
            return f"Your cart totals ₹{cart['total']}."
        if action == "repeat":
            prior = cart["previous"]
            if "friday" in t:
                prior = [
                    o
                    for o in prior
                    if datetime.fromtimestamp(o["created"], ZoneInfo("Asia/Kolkata")).weekday() == 4
                ]
            if p.restaurant_name:
                prior = [
                    o for o in prior if p.restaurant_name in o["items"][0]["restaurant"].lower()
                ]
            if not prior:
                return "No matching meal in your preference history. What would you like instead?"
            counts = Counter(
                tuple((i["dish_id"], i["quantity"]) for i in o["items"]) for o in prior
            )
            best = (
                max(
                    prior,
                    key=lambda o: counts[tuple((i["dish_id"], i["quantity"]) for i in o["items"])],
                )
                if "usual" in t
                else prior[0]
            )
            send(
                "cart",
                data=await call(
                    "add_to_cart",
                    operation="repeat",
                    order_id=best["order_id"],
                    version=cart["version"],
                    **limits,
                ),
            )
            return "Rechecked your past meal and added it. Ask for a preview when ready."
        if action in ["set", "remove", "replace"]:
            matches = [i for i in items if not p.dish_name or p.dish_name in i["name"].lower()]
            if not matches or (len(matches) > 1 and "last" not in t and not state.get("last")):
                return "Which item should I change?"
            old = next((i for i in matches if i["dish_id"] == state.get("last")), matches[-1])
            if action != "replace":
                changed = await call(
                    "add_to_cart",
                    operation=action,
                    dish_id=old["dish_id"],
                    quantity=p.quantity,
                    version=cart["version"],
                    **limits,
                )
                send("cart", data=changed)
                return f"Cart updated to ₹{changed['total']}."
            state["replace"] = old["dish_id"]
            p.restaurant_name = old["restaurant"]
            p.dish_name = ""
            if "less" in t or "kam" in t:
                p.max_spice = max(0, old["spice_level"] - 1)
        if p.sort == "price" and (items or state.get("choices")):
            p.max_price = max(0, (items or state["choices"])[-1]["price"] - 1)
    choices = state.get("choices", [])
    if action == "add" and choices and not p.dish_name and not p.query:
        if p.index < 0 or p.index >= len(choices):
            return "Which listed dish should I add?"
        choice = choices[p.index]
    else:
        if action == "add" and not (p.query or p.dish_name):
            return "What would you like me to add?"
        if not p.dish_name and action == "search" and ("less spicy" in t or "kam spicy" in t):
            p.dish_name = state.get("dish_name", "")
        state["dish_name"] = p.dish_name
        args = p.model_dump(exclude={"action", "index", "people"}, exclude_none=True)
        result = await call("search_restaurants", **{**args, **limits})
        choices = [r["matches"][0] for r in result["restaurants"]][:3]
        state["choices"] = choices
        state["quantity"] = p.quantity
        if p.courses:
            send("meals", data=result["meals"], limits=limits)
            return (
                "Here are eligible combinations."
                if result["meals"]
                else "No complete combination fits. Which course can change?"
            )
        if not choices:
            if result.get("next_open"):
                return f"No restaurants are open in your city. The next scheduled opening is {result['next_open']} IST."
            alt = result["alternatives"]
            if alt.get("min_eta"):
                return f"No exact match. Would {alt['min_eta']} minutes work?"
            if alt.get("min_budget"):
                return f"No exact match. Prices start at ₹{alt['min_budget']}. Review your budget in preferences or try another dish."
            if p.dish_name or p.cuisine or p.restaurant_name or p.query:
                alternative = await call(
                    "search_restaurants", **limits, quantity=p.quantity, sort="price", limit=3
                )
                other = [r["matches"][0] for r in alternative["restaurants"]]
                if other:
                    state["choices"] = other
                    send("choices", data=other, limits=limits, alternative=True)
                    if "compare" in t and len(other) > 1:
                        await compare(other, send, metrics)
                    return "No exact match is open. Would you like a different dish from these alternatives?"
            return "No open match meets your restrictions. Would you like to try another dish?"
        if action != "add":
            send(
                "choices",
                data=choices,
                limits=limits,
                weather=result.get("weather"),
                meal=result.get("meal"),
            )
            if action == "replace":
                return "Choose a replacement with “add first” or “add second”."
            if "compare" in t and len(choices) > 1:
                await compare(choices, send, metrics)
                return "Options are numbered in display order."
            first = choices[0]
            return f"{first['name']} costs ₹{first['price']} with an estimated {first['eta']} min delivery. It matches the active filters and has no listed conflict."
        choice = choices[0]
    replacing = state.pop("replace", None)
    qty = p.quantity if p.quantity > 1 else state.get("quantity", 1)
    changed = await call(
        "add_to_cart",
        dish_id=replacing or choice["dish_id"],
        operation="replace" if replacing else "add",
        replace_id=choice["dish_id"] if replacing else "",
        quantity=qty,
        version=cart["version"],
        **limits,
    )
    state["last"] = choice["dish_id"]
    send("cart", data=changed)
    return f"Added {qty} × {choice['name']}. Your total is ₹{changed['total']}. Ask for a preview to continue."


class Blocked(Exception):
    pass
