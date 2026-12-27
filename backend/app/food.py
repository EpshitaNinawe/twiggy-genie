"""Editorial descriptors only. Never derive safety, price or availability from these."""

import re
from functools import lru_cache

GROUPS = {
    "dessert sweet indian_sweets cold": "Rasmalai",
    "dessert sweet cold": "Fruit Custard",
    "dessert sweet indian_sweets crunchy": "Peanut Chikki",
    "dessert sweet indian_sweets hot": "Gulab Jamun",
    "dessert sweet bakery chocolate": "Chocolate Brownie",
    "starter snack street_food crunchy crispy tangy": "Pani Puri|Bhel Puri",
    "starter snack street_food": "Vada Pav|Dabeli|Chicken Kathi Roll|Paneer roll",
    "starter snack breakfast south_indian crispy crunchy": "Medu Vada",
    "starter light tangy": "Sprouts Chaat",
    "starter light salad": "Paneer Tikka Salad|Quinoa Salad",
    "starter chinese": "Veg Manchurian|Chilli Paneer",
    "starter seafood crispy crunchy": "Fish Fry",
    "main breakfast south_indian crispy crunchy": "Mysore Masala Dosa|Masala Dosa",
    "main breakfast south_indian": "Rava Upma|Idli Sambar",
    "main rice south_indian sour tangy": "Lemon Rice",
    "main curry south_indian": "Chettinad Chicken",
    "main chinese": "Kung Pao Chicken|Veg Hakka Noodles",
    "main chinese rice": "Schezwan Fried Rice|Egg Fried Rice",
    "main rice biryani filling": "Paneer Biryani|Egg Biryani|Veg Dum Biryani|Mutton Biryani|Hyderabadi Chicken Biryani",
    "main street_food filling": "Pav Bhaji",
    "main light": "Millet Khichdi",
    "main filling": "Grilled Chicken Bowl|Veg Thali",
    "main rice": "Jeera Rice",
    "main bread filling": "Chole Bhature|Aloo Paratha",
    "main curry": "Dal Makhani|Rogan Josh|Butter Chicken|Paneer Butter Masala|Kadai Paneer|Dal",
    "main curry seafood": "Crab Masala|Prawn Curry",
}
DESCRIPTORS = {name: tags.split() for tags, names in GROUPS.items() for name in names.split("|")}
BASE = {name.casefold(): tags for name, tags in DESCRIPTORS.items()}


def base(name):
    return re.sub(r"(?:\s*\([^()]+\))+$", "", name.strip()).casefold()


@lru_cache(maxsize=4096)
def tags_for(name):
    tags = BASE.get(base(name), [])
    if (
        any(w in base(name).split() for w in ("chicken", "mutton", "fish", "prawn", "crab"))
        or base(name) == "rogan josh"
    ):
        tags = tags + ["meat"]
    return tuple(tags if not tags or "sweet" in tags else tags + ["savoury"])


def fits(name, required, excluded):
    labels = tags_for(name)
    return all(x in labels for x in required) and not any(
        x in labels or x.casefold() in name.casefold() for x in excluded
    )


def valid(d, s):
    """Reject a mismatched tool card even if it was returned in the wrong group."""
    price = d["price"]
    return (
        d.get("eligible")
        and d.get("available")
        and fits(d["name"], s.tags, s.exclude)
        and s.dish_name.lower() in d["name"].lower()
        and s.restaurant_name.lower() in d["restaurant"].lower()
        and s.cuisine.lower() in d["cuisine"].lower()
        and s.min_spice <= d["spice_level"] <= s.max_spice
        and (s.spice_level is None or s.spice_level == d["spice_level"])
        and (s.budget is None or price * s.quantity <= s.budget)
        and (s.max_eta is None or d["eta"] <= s.max_eta)
        and price >= s.min_price
        and (s.max_price is None or price <= s.max_price)
    )
