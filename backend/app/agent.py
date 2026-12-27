"""Bounded orchestration over an authenticated remote MCP session."""

import re
from collections import Counter
from datetime import datetime
from time import monotonic
from zoneinfo import ZoneInfo

from .comparison import compare
from .food import base, valid
from .language import language
from .planner import interpret
from .schemas import Search

APPROVE = {
    "haan",
    "yes",
    "हाँ",
    "हां",
    "पुष्टि करें",
    "confirm",
    "yes, confirm",
    "place it",
    "confirm order now",
    "haan confirm",
    "haan order karo",
    "हाँ पुष्टि करें",
}
REJECT = {
    "nahi rehne do",
    "नहीं रहने दो",
    "reject",
    "no",
    "no thanks",
    "nahi",
    "nahi karo",
    "cancel preview",
    "नहीं",
}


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
        info = dict(name=name, call_id=metrics["calls"], operation=args.get("operation"))
        start = monotonic()
        send("tool", **info, status="running")
        try:
            result = await session.call_tool(name, args)
        except Exception:
            send("tool", **info, status="failed")
            raise
        data = {k: v for k, v in (result.structuredContent or {}).items() if v is not None}
        ok = data.get("ok", False)
        send(
            "tool",
            **info,
            ms=round(1000 * (monotonic() - start)),
            status="done" if ok else "blocked",
            code=data.get("code"),
        )
        if not ok and not data.get("challenge"):
            metrics["success"] = False
            raise Blocked(data.get("code", "INVALID_INPUT"))
        return data

    t = text.lower().strip(" .!।")
    lang = metrics.get("language", "auto")
    if lang == "auto":
        lang = language(text)
    metrics.update(provider="command", language=lang)

    def say(en, hi, mixed):
        return hi if lang == "hi" else mixed if lang == "hinglish" else en

    pending = state.pop("pending", None)
    if t == "/reset":
        if pending:
            try:
                await call("preview_order", reject_id=pending["confirmation_id"])
            except Blocked:
                pass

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
        return say(
            "Order placed. Track it here.",
            "ऑर्डर हो गया। यहाँ स्थिति देखें।",
            "Order ho gaya. Yahan track karein.",
        )
    if pending:
        try:
            await call("preview_order", reject_id=pending["confirmation_id"])
        except Blocked as exc:
            if str(exc) not in ("CART_CHANGED", "INVALID_CONFIRMATION", "CONFIRMATION_EXPIRED"):
                raise
    if t in REJECT:
        return say(
            "No order was placed. Your cart is unchanged.",
            "ऑर्डर नहीं किया। कार्ट वही है।",
            "Order nahi kiya. Cart wahi hai.",
        )
    if t in APPROVE:
        return say(
            "Please ask for a fresh preview before confirming.",
            "पहले ऑर्डर का प्रीव्यू देखें।",
            "Pehle order ka preview dekhein.",
        )
    p = await interpret(text, metrics, grounded=bool(pending or state.get("last")))
    action = p.action
    limits = stricter(state, p)
    if action not in ("add", "replace"):
        state.pop("replace", None)
    if action == "decline":
        return say("No changes made.", "कोई बदलाव नहीं हुआ।", "Koi change nahi kiya.")
    if action == "cancel":
        o = await call("track_order")
        send("order", data=await call("cancel_order", order_id=o["order_id"]))
        return say("Order cancelled.", "ऑर्डर रद्द हुआ।", "Order cancel ho gaya.")
    if action == "details" or (
        action == "compare" and state.get("choices") and not p.tags and not p.dish_name
    ):
        options = state.get("choices", [])
        if p.index >= len(options):
            return say("Which dish should I show?", "कौन सा खाना दिखाऊँ?", "Kaunsa dish dikhaun?")
        if action == "compare":
            if len(options) < 2:
                return "I need two matching dishes to compare."
            send("comparison", data=options)
            await compare(options, send, metrics)
            return "Compared the last listed options."
        chosen = options[p.index]
        menu = await call("get_menu", restaurant_id=chosen["restaurant_id"])
        match = next(
            (
                d
                for d in menu["dishes"]
                if d["dish_id"] == chosen["dish_id"]
                and valid(d, Search(**state.get("filters", {})))
            ),
            None,
        )
        if not match:
            return say("That option is unavailable.", "यह उपलब्ध नहीं है।", "Yeh available nahi hai.")
        state["choices"] = [match]
        send("choices", data=[match], limits=limits, heading="Dish details")
        return (
            f"{match['name']} · ₹{match['price']} · {match['eta']} min · "
            + say("Listed allergens", "दर्ज एलर्जी", "Listed allergens")
            + " · "
            + (
                ", ".join(match["allergens"]) or "—"
                if match["allergens"] is not None
                else "Unknown"
            )
        )
    if action == "search" and p.budget is not None and p.budget > limits["budget"]:
        return say(
            "A lower budget is active. Start a new chat to change it. Cart and profile caps still apply.",
            "कम बजट लागू है। बदलाव के लिए नई चैट शुरू करें।",
            "Pehle ka budget kam hai. Badalne ke liye new chat shuru karein.",
        )
    if action == "search" and state.get("filters"):
        prev = Search(**state["filters"])
        if "same restaurant" in p.normal and state.get("choices"):
            p.restaurant_name = state["choices"][0]["restaurant"]
        if not (p.dish_name or p.tags or p.cuisine or p.restaurant_name or p.courses or p.query):
            if not p.exclude and not (p.min_spice and "sweet" in prev.tags):
                p.tags = prev.tags
                p.dish_name = prev.dish_name
                p.cuisine = prev.cuisine
                p.restaurant_name = prev.restaurant_name
            if prev.max_price is not None and not p.exclude:
                p.max_price = min(
                    prev.max_price, p.max_price if p.max_price is not None else prev.max_price
                )
            if not p.explicit_qty and p.people == 1:
                p.quantity = prev.quantity
            if not p.min_spice and p.max_spice == 5:
                p.min_spice, p.max_spice = prev.min_spice, prev.max_spice
        p.exclude = [
            x
            for x in dict.fromkeys(prev.exclude + p.exclude)
            if x not in p.tags and x != p.dish_name
        ]
        if "same restaurant" in p.normal and state.get("choices"):
            p.exclude.append(state["choices"][0]["name"])
    state["people"] = p.people
    if action != "search":
        send("intent", action=action, language=lang, **p.search_args())
    if action == "clarify":
        if "quantity" in p.normal.split():
            return say(
                "What quantity should I use?", "कितनी मात्रा चाहिए?", "Kitni quantity chahiye?"
            )
        if p.explicit_qty:
            return say("Which item should I change?", "कौन सा आइटम बदलूँ?", "Kaunsa item badlun?")
        return say(
            "What dish, cuisine or budget would you like?",
            "आपको क्या चाहिए और बजट कितना है?",
            "Kya khana hai ya kitna budget hai?",
        )
    if action == "track":
        o = await call("track_order")
        send("order", data=o)
        return (
            say("Order status · ", "ऑर्डर की स्थिति · ", "Aapka order · ")
            + o["status"].replace("_", " ").lower()
        )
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
            return say(
                "Preview blocked. Check the cart before choosing a replacement.",
                "प्रीव्यू नहीं बन सका। कार्ट जाँचें।",
                "Preview nahi bana. Cart check karein.",
            )
        state["pending"] = {"confirmation_id": result.pop("confirmation_id")}
        send("preview", data=result)
        return say(
            "Check your order and address. Confirm to place it or reject to keep shopping.",
            "ऑर्डर और पता जाँचें। पुष्टि करें या मना करें।",
            "Order aur address check karein. Confirm ya reject karein.",
        )
    items = []
    if action in ["cart", "set", "increase", "decrease", "remove", "replace", "repeat", "add"] or (
        p.sort in ("price", "eta")
        and not state.get("choices")
        and ("isse" in p.normal or "than" in p.normal)
    ):
        cart = await call("view_cart", memory=action == "repeat")
        items = cart["items"]
        if action == "cart":
            send("cart", data=cart)
            return say("Your cart total", "कार्ट का कुल", "Cart ka total") + f" · ₹{cart['total']}"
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
            if p.normal.startswith("history "):
                send("cart", data=best)
                return "This is your previous meal. Say reorder to check current availability and add it."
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
        if action in ["set", "increase", "decrease", "remove", "replace"]:
            if (
                action == "remove"
                and not p.dish_name
                and not re.fullmatch(
                    r"(?:(?:please|isko|ise|ye|yeh) )?(?:remove|delete|hata|hatao)(?: (?:it|this|that|the last item|last|kar do|do|karo))?",
                    p.normal,
                )
            ):
                return say("Which dish should I remove?", "कौन सी डिश हटाऊँ?", "Kaunsi dish hataun?")
            matches = [i for i in items if not p.dish_name or p.dish_name in i["name"].lower()]
            if (
                not matches
                or (p.dish_name and len(matches) > 1)
                or (
                    len(matches) > 1
                    and (
                        "last" not in t and state.get("last") not in [i["dish_id"] for i in matches]
                    )
                )
            ):
                return say("Which item should I change?", "कौन सा आइटम बदलूँ?", "Kaunsa item badlun?")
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
                if pending and changed["items"]:
                    result = await call("preview_order", **limits)
                    state["pending"] = {"confirmation_id": result.pop("confirmation_id")}
                    send("preview", data=result)
                    return say(
                        "Review the new total before confirming.",
                        "नया कुल देखकर पुष्टि करें।",
                        "Naya total check karke confirm karein.",
                    )
                return (
                    say("Cart updated", "कार्ट बदला", "Cart update hua") + f" · ₹{changed['total']}"
                )
            state["replace"] = old["dish_id"]
            p.quantity = old["quantity"]
            p.restaurant_name = old["restaurant"]
            p.dish_name = ""
            p.exclude.append(old["name"])
            if "less" in t or "kam" in t:
                p.max_spice = max(0, old["spice_level"] - 1)
    choices = state.get("choices", [])
    choices_before = bool(choices)
    if (choices or items) and re.search(
        r"\b(isse|cheaper|faster|aur sasta|than|quicker)\b", p.normal + " " + t
    ):
        reference = (choices or items)[0]
        if p.sort == "price":
            p.max_price = min(
                p.max_price if p.max_price is not None else 10**6, reference["price"] - 1
            )
        if p.sort == "eta":
            if reference["eta"] <= 1:
                return "No faster option is available."
            p.max_eta = min(limits.get("max_eta", 1440), reference["eta"] - 1)
            limits["max_eta"] = p.max_eta
    if action == "add" and p.dish_name and not p.query and not p.tags:
        matched = [d for d in choices if p.dish_name in d["name"].lower()]
        if len(matched) == 1 and not p.restaurant_name:
            choices = matched
            p.dish_name = ""
            p.index = 0
    if action == "add" and choices and not p.dish_name and not p.query and not p.tags:
        if len(choices) > 1 and not re.search(r"\b(first|second|third|this|that|isko)\b", p.normal):
            return say("Which option number?", "कौन सा विकल्प?", "Kaunsa option?")
        if p.index < 0 or p.index >= len(choices):
            return "Which listed dish should I add?"
        choice = choices[p.index]
    else:
        if action == "add" and not (p.query or p.dish_name):
            return "What would you like me to add?"
        if action == "add" and p.query.startswith("R") and not p.dish_name:
            return "Which dish from this restaurant should I add?"
        args = {**p.search_args(), **limits}
        filters = Search.model_validate(args)
        state["filters"] = args
        result = await call("search_restaurants", **args)
        if action == "search":
            effective = {
                **args,
                **{k: v for k, v in result.get("filters", {}).items() if v is not None},
            }
            send(
                "intent",
                action=action,
                language=lang,
                operator=p.operator,
                scope=p.scope,
                **effective,
            )
        pool = [d for r in result["restaurants"] for d in r["matches"] if valid(d, filters)]

        def rank(d):
            return {
                "best": -d["score"],
                "eta": d["eta"],
                "price": d["price"],
                "rating": -d["restaurant_rating"],
            }[p.sort]

        choices = []
        for d in sorted(pool, key=rank):
            if base(d["name"]) not in [base(i["name"]) for i in choices]:
                choices.append(d)
            if len(choices) == 3:
                break
        if len(choices) == 1:
            # For a specific dish, compare distinct restaurants, not size variants.
            seen = {choices[0]["restaurant_id"]}
            for dish in sorted(pool, key=rank):
                if dish["restaurant_id"] not in seen:
                    choices.append(dish)
                    seen.add(dish["restaurant_id"])
                if len(choices) == 3:
                    break
        state["choices"] = choices
        state["quantity"] = p.quantity
        if p.courses:
            state["choices"] = []
            send("meals", data=result["meals"], limits=limits)
            return (
                "Here are eligible combinations."
                if result["meals"]
                else "No complete combination fits. Which course can change?"
            )
        if not choices:
            alt = result["alternatives"]
            hint = ""
            if result.get("next_open"):
                hint = f" · {result['next_open']} IST"
            elif alt.get("min_budget"):
                hint = f" · {say('Starts at', 'न्यूनतम', 'Minimum')} ₹{alt['min_budget']}"
            elif alt.get("min_eta"):
                hint = f" · {alt['min_eta']} min"
            return (
                say(
                    "No exact match is open with those filters. Change the dish, budget or ETA?",
                    "इन शर्तों पर अभी कुछ नहीं मिला। बजट, समय या डिश बदलें?",
                    "In filters mein abhi koi match nahi mila. Budget, time ya dish badlein?",
                )
                + hint
            )
        if action != "add":
            send(
                "choices",
                data=choices,
                limits={**limits, "quantity": p.quantity},
                replace_id=state.get("replace"),
                criteria={**args, **result.get("filters", {})},
                weather=result.get("weather"),
                meal=result.get("meal"),
                heading=(
                    say("Sweet picks", "मीठे विकल्प", "Kuch meetha")
                    if "sweet" in p.tags
                    else p.dish_name.title()
                    or p.cuisine.title()
                    or (
                        p.tags[0].title()
                        if p.tags
                        else "Spicy picks"
                        if p.min_spice
                        else "Mild picks"
                        if p.max_spice < 5
                        else "Your matches"
                    )
                ),
            )
            if action == "replace":
                return "Choose a replacement with “add first” or “add second”."
            if action == "compare" and len(choices) > 1:
                send("comparison", data=choices)
                await compare(choices, send, metrics)
                return "Options are numbered in display order."
            budget = result.get("filters", {}).get("budget", limits.get("budget"))
            if (
                p.sort in ("price", "eta")
                and not (choices_before or items)
                and re.search(r"\b(isse|than|cheaper|faster)\b", p.normal + " " + t)
            ):
                return say(
                    "Sorted options shown. Which dish should I compare with?",
                    "ये विकल्प क्रम में हैं। किस डिश से तुलना करूँ?",
                    "Options sort kiye hain. Kis dish se compare karun?",
                )
            prefix = f"₹{budget} · " if budget is not None else ""
            return prefix + say(
                "These match your filters. Which would you like?",
                "ये विकल्प आपकी पसंद से मेल खाते हैं। कौन सा लें?",
                "Ye options aapki pasand se match karte hain. Kaunsa try karenge?",
            )
        choice = choices[0]
    replacing = state.pop("replace", None)
    qty = p.quantity if p.explicit_qty or p.quantity > 1 else state.get("quantity", 1)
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
    return f"{qty} × {choice['name']} · ₹{changed['total']} · " + say(
        "Cart updated. Ask for a preview.",
        "कार्ट बदला। प्रीव्यू देखें।",
        "Cart update hua. Preview dekhein.",
    )


class Blocked(Exception):
    pass
