"""Independent expectations for mixed language search and references. No model key."""

import json, sys, os
from pathlib import Path
from collections import Counter
import httpx

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "backend"))
from app.planner import local

CASES = """hinglish|kuch meeta and budget 500 rupee|sweet budget=500
hinglish|kuch meeta aur budget 500 rupee|sweet budget=500
hinglish|kuch meetha under 500|sweet budget=499
hinglish|mujhe mithai chahiye|indian_sweets
hi|मुझे कुछ मीठा खाना है|sweet
hi|पांच सौ के अंदर मिठाई|budget=500 indian_sweets
en|sweet dish under 300|sweet budget=299
en|dessert below 250|dessert budget=249
hinglish|chocolate wala kuch|chocolate
hinglish|kuch thanda aur meetha|cold sweet
hinglish|meetha nahi chahiye|!sweet
hinglish|kuch spicy chahiye|min_spice=4
hinglish|kam teekha|max_spice=2
hi|ज्यादा तीखा नहीं|max_spice=2
hinglish|peanuts nahi|-peanut
hi|बिना मूंगफली वाला खाना|-peanut
en|veg food under 300|diet=veg budget=299
hinglish|Jain food 30 minutes mein|diet=jain max_eta=30
hinglish|egg nahi hona chahiye|-egg
hinglish|mera budget 500 hai|budget=500
hinglish|do logo ke liye kuch|people=2 quantity=2
hinglish|isse sasta|sort=price
hinglish|pehla add karo|action=add index=0
hinglish|dusra dikhao|action=details index=1
hinglish|do kar do|action=set quantity=2
hinglish|ek hi rehne do|action=set quantity=1
hinglish|cart mein add mat karna|action=decline
hinglish|abhi order mat karna|action=decline
hinglish|haan lekin quantity badhao|action=increase
hinglish|mera order kaha hai|action=track
hi|पाँच सौ रुपये के अंदर कुछ मीठा बताओ।|budget=500 sweet
hi|मुझे कुछ तीखा चाहिए।|min_spice=4
hi|मुझे शाकाहारी खाना चाहिए।|diet=veg
hi|मुझे जैन खाना चाहिए।|diet=jain
hi|थोड़ा कम तीखा चाहिए।|max_spice=2
hi|मुझे कुछ सस्ता दिखाओ।|sort=price
hi|इसे हटा दो।|action=remove
hi|दो कर दो।|action=set quantity=2
hi|एक ही रहने दो।|action=set quantity=1
hi|इससे सस्ता कुछ है?|sort=price
hi|मेरा ऑर्डर कहाँ है?|action=track
hi|ऑर्डर कैंसल कर दो।|action=cancel
hi|गुलाब जामुन दिखाओ।|dish_name=gulab_jamun
hi|३० मिनट में मिठाई|indian_sweets max_eta=30
hinglish|Metha chahiye 500 tak|sweet budget=500
hinglish|mitha 500 se kam|sweet budget=499
hinglish|methi chahiye|dish_name=methi
hinglish|bina moongfali 500 rupaye|-peanut budget=500
hinglish|meetha nahi kuch spicy chahiye|!sweet min_spice=4
hinglish|paneer nahi chahiye|!paneer
hinglish|2 logon ke liye 500 ke andar 30 minute mein|people=2 quantity=2 budget=500 max_eta=30
hinglish|200 se 400 ke beech kuch|budget=400 min_price=200
hinglish|isse jaldi deliver hone wala dikhao|sort=eta
hinglish|peanuts bilkul nahi|-peanut
hinglish|mujhe meethaa chahiye|sweet
hinglish|halka spicy kuch|max_spice=2
en|dessserts under ₹500|sweet budget=499
en|sugary snacks|sweet snack
en|sweets for two under 800|sweet quantity=2 budget=799
en|ice cream under Rs 300|ice_cream budget=299
en|between 200 and 400|budget=400 min_price=200
en|minimum 250|min_price=250
en|around 500|target_price=500
en|2 people ₹250 per person|budget=500 quantity=2
en|500 per item|max_price=500
en|sweet 500 only|sweet budget=500
en|non veg maximum 450|meat diet=nonveg budget=450
en|chicken biryani for two|dish_name=chicken_biryani quantity=2
en|no peanuts or dairy|-peanut -dairy
en|veggie breakfast within 45 minutes|breakfast max_eta=45
en|chocolate dessert under 1 rupee|chocolate budget=0
en|show my cart|action=cart
en|add first|action=add
en|preview|action=preview
en|order status|action=track
en|sweet without milk|sweet -milk
en|no sweets|!sweet
en|crispy vegetarian snacks|crispy snack diet=veg
en|five hundred rupees|budget=500
en|low cost sweet below 500|sweet budget=499""".splitlines()


def check(line):
    lang, text, expected = line.split("|")
    attrs = {"language": lang, "action": "search", "budget": None}
    tags = []
    exclude = []
    allergens = []
    for term in expected.split():
        if "=" in term:
            k, v = term.split("=")
            attrs[k] = int(v) if v.isdigit() else v.replace("_", " ")
        elif term.startswith("!"):
            exclude.append(term[1:])
        elif term.startswith("-"):
            allergens.append(term[1:])
        else:
            tags.append(term)
    plan = local(text)
    errors = [k for k, v in attrs.items() if getattr(plan, k) != v]
    if not set(tags) <= set(plan.tags) or not set(exclude) <= set(plan.exclude):
        errors.append("category")
    if sorted(allergens) != sorted(plan.allergens):
        errors.append("allergens")
    return lang, text, attrs, tags, exclude, errors


def main():
    assert not os.getenv("GEMINI_API_KEY") and os.getenv("EVAL_CLOCK")
    results = []
    with httpx.Client(base_url="http://127.0.0.1:8129", timeout=30) as h:
        for i, line in enumerate(CASES, 1):
            lang, text, attrs, tags, exclude, errors = check(line)
            row = dict(
                id=i,
                lang=lang,
                errors=errors,
                category=bool(tags or exclude),
                budget=attrs["budget"] is not None,
                search=attrs["action"] == "search",
            )
            results.append(row)
            if not row["search"]:
                continue
            token = (
                h.post("/api/eval/token", json=dict(city="Pune", diet="nonveg"))
                .raise_for_status()
                .json()["token"]
            )
            headers = {"Authorization": "Bearer " + token}

            def cart():
                return h.get("/api/cart", headers=headers).raise_for_status().json()

            before = cart()
            events = [
                json.loads(s)
                for s in h.post("/api/chat", headers=headers, json={"message": text})
                .raise_for_status()
                .text.splitlines()
            ]
            choices = [d for e in events if e["type"] == "choices" for d in e["data"]]
            row["cards"] = len(choices)
            if before != cart() or any(e.get("name") == "add_to_cart" for e in events):
                errors.append("mutation")
            if (
                events[-1].get("language") != lang
                or events[-1].get("provider") != "local"
                or not events[-1].get("success")
            ):
                errors.append("route")
            if not choices and not any(
                e["type"] == "text"
                and any(s in e["text"] for s in ["No exact", "नहीं मिला", "nahi mila"])
                for e in events
            ):
                errors.append("response")
            if i <= 10 and not choices:
                errors.append("missing")
            for d in choices:
                sweet = d["name"].split(" (")[0] in [
                    "Gulab Jamun",
                    "Peanut Chikki",
                    "Rasmalai",
                    "Chocolate Brownie",
                    "Fruit Custard",
                ]
                if not (
                    d["eligible"]
                    and set(tags) <= set(d["tags"])
                    and not set(exclude) & set(d["tags"])
                    and not any(x in d["name"].lower() for x in exclude)
                    and ("sweet" not in tags or sweet)
                    and ("sweet" not in exclude or not sweet)
                    and attrs.get("min_spice", 0) <= d["spice_level"] <= attrs.get("max_spice", 5)
                    and d["eta"] <= attrs.get("max_eta", 999)
                    and d["price"] >= attrs.get("min_price", 0)
                    and d["price"] <= attrs.get("max_price", 9999)
                    and attrs.get("dish_name", "") in d["name"].lower()
                    and (
                        attrs["budget"] is None
                        or d["price"] * attrs.get("quantity", 1) <= attrs["budget"]
                    )
                    and (attrs.get("diet") not in ["veg", "jain"] or d["veg_type"] == "veg")
                    and (attrs.get("diet") != "jain" or d["jain_friendly"])
                    and not set(d["allergens"])
                    & {"dairy" if a == "milk" else a for a in local(text).allergens}
                ):
                    errors.append("irrelevant")
    print(Counter(x["lang"] for x in results), [r for r in results if r["errors"]])
    target = root / "evals/results" / os.environ.get("LANGUAGE_RUN", "review") / "language.json"
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_text(json.dumps(results, indent=2))
    assert not any(r["errors"] for r in results)


if __name__ == "__main__":
    main()
