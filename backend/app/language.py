"""Normalize domain words only. No fuzzy changes to numbers, exclusions or commands."""

import re
from difflib import get_close_matches

from .food import BASE

WORDS = {
    "कुछ": "kuch",
    "मुझे": "mujhe",
    "मेरे": "mere",
    "मेरा": "mera",
    "मीठा": "sweet",
    "मीठी": "sweet",
    "मिठाई": "mithai",
    "मिठाइयाँ": "mithai",
    "गुलाब": "gulab",
    "जामुन": "jamun",
    "रसमलाई": "rasmalai",
    "चॉकलेट": "chocolate",
    "ठंडा": "cold",
    "गरम": "hot",
    "तीखा": "spicy",
    "तीखी": "spicy",
    "चटपटा": "spicy",
    "हल्का": "halka",
    "कम": "kam",
    "ज्यादा": "zyada",
    "ज़्यादा": "zyada",
    "सस्ता": "cheap",
    "जल्दी": "fast",
    "शाकाहारी": "veg",
    "जैन": "jain",
    "मांसाहारी": "nonveg",
    "बिना": "bina",
    "मूंगफली": "peanut",
    "मूँगफली": "peanut",
    "दूध": "milk",
    "अंडा": "egg",
    "अंडे": "egg",
    "पनीर": "paneer",
    "चिकन": "chicken",
    "बिरयानी": "biryani",
    "डोसा": "dosa",
    "दाल": "dal",
    "चावल": "rice",
    "नहीं": "nahi",
    "नही": "nahi",
    "मत": "mat",
    "और": "aur",
    "के": "ke",
    "अंदर": "andar",
    "तक": "tak",
    "से": "se",
    "में": "mein",
    "बजट": "budget",
    "रुपये": "rs",
    "रुपए": "rs",
    "रुपया": "rs",
    "सौ": "hundred",
    "हजार": "thousand",
    "हज़ार": "thousand",
    "मिनट": "minutes",
    "लोगों": "logon",
    "लोग": "log",
    "लिए": "liye",
    "एक": "1",
    "दो": "do",
    "तीन": "3",
    "चार": "4",
    "पाँच": "5",
    "पांच": "5",
    "छह": "6",
    "सात": "7",
    "आठ": "8",
    "नौ": "9",
    "दस": "10",
    "तीस": "30",
    "बीस": "20",
    "कार्ट": "cart",
    "ऑर्डर": "order",
    "कैंसल": "cancel",
    "रद्द": "cancel",
    "कहाँ": "kaha",
    "कहां": "kaha",
    "है": "hai",
    "कर": "kar",
    "करो": "karo",
    "जोड़ो": "add",
    "डाल": "daal",
    "हटा": "hata",
    "इसे": "isko",
    "ही": "hi",
    "रहने": "rehne",
    "दिखाओ": "dikhao",
    "बताओ": "batao",
    "पहला": "first",
    "दूसरा": "second",
    "चाहिए": "chahiye",
    "खाना": "khana",
    "नाश्ता": "breakfast",
    "क्या": "kya",
    "बढ़ाओ": "badhao",
    "कमतर": "less",
}
ALIASES = {
    "sweet": "meetha mitha meeta metha meethi meethaah meethaa meethaah mithi sweets sugary desserts dessert",
    "spicy": "teekha tikha teekhi chatpata masaledar spicey",
    "cold": "thanda thandi chilled",
    "hot": "garam",
    "peanut": "moongfali mungfali peanuts groundnuts groundnut",
    "nahi": "nahin nai nhi",
    "egg": "anda eggs",
    "milk": "doodh",
    "cheap": "sasta sasti cheaper cheapest",
    "fast": "jaldi faster fastest quick",
    "first": "pehla pehle pahla",
    "second": "dusra doosra dusre",
    "third": "teesra tisra",
    "veg": "vegetarian veggie shakahari",
    "rs": "rupee rupees rupaye rupay rupaiye inr",
    "hundred": "sau",
    "thousand": "hazaar hazar",
    "biryani": "biriyani biryanis",
    "roll": "rolls",
    "savoury": "savory namkeen",
    "snack": "snacks",
    "tangy": "khatta",
    "chocolate": "chocolaty chocolatey",
    "crispy": "kurkura",
}
WORDS.update({v: k for k, vs in ALIASES.items() for v in vs.split()})
for i, values in enumerate(
    [
        "zero",
        "one ek",
        "two",
        "three teen",
        "four chaar",
        "five paanch panch",
        "six chhe",
        "seven saat",
        "eight aath",
        "nine nau",
        "ten dus",
    ]
):
    WORDS.update(dict.fromkeys(values.split(), str(i)))
FUZZY = [
    "meetha",
    "mithai",
    "dessert",
    "chocolate",
    "biryani",
    "spicy",
    "noodles",
    "paneer",
    "sweet",
    "brownie",
]


def language(text):
    if re.search("[\u0900-\u097f]", text):
        return "hi"
    return (
        "hinglish"
        if re.search(
            r"\b(kuch|mujhe|me+th?a|mitha|mithai|teekha|tikha|chahiye|mera|aur|wala|dikhao|karo|kar|nahi|mat|logo?n?|kam|isse|mein|andar|haan|sasta|rehne|lekin|pehla|dusra|bina|rupaye|zyada|batao|jaldi|isko|thoda|badhao|kaha|paanch)\b",
            text.lower(),
        )
        else "en"
    )


def normalize(text):
    t = text.casefold().translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    t = (
        re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)
        .replace("₹", " rs ")
        .replace("rs.", "rs ")
        .replace("don't", "dont")
    )
    t = re.sub(r"(?<=\d)(?=[a-z])|(?<=[a-z])(?=\d)", " ", t)

    def word(w):
        if w in WORDS:
            return WORDS.get(WORDS[w], WORDS[w])
        if (
            w.isascii()
            and w.isalpha()
            and len(w) >= 5
            and w not in ("methi", "sweat", "desert", "sheet", "sweets")
        ):
            near = get_close_matches(w, FUZZY, 1, 0.84)
            if near:
                return WORDS.get(near[0], near[0])
        return w

    t = " ".join(word(w) for w in re.findall(r"[a-z]+|\d+(?:\.\d+)?|[ऀ-ॿ]+", t.replace("।", " ")))
    t = re.sub(r"\bnon veg\b", "nonveg", t)
    t = re.sub(
        r"\bdo (?=hundred|thousand|log|kar|people|plate|piece|paneer|dosa|biryani|roll|gulab|idli|chicken)",
        "2 ",
        t,
    )
    t = re.sub(
        r"\b(\d+) (hundred|thousand)\b",
        lambda m: str(int(m[1]) * (100 if m[2] == "hundred" else 1000)),
        t,
    )
    return t


def numbers(t, p):
    # Consume typed spans before interpreting quantity.
    def take(expr, fn):
        nonlocal t
        m = re.search(r"\b(?:" + expr + r")\b", t)
        if m:
            fn(m)
            t = t[: m.start()] + " " + t[m.end() :]
        return m

    def guests(m):
        p.people = p.quantity = int(m[1])

    take(r"(\d+) (?:people|persons?|logo?n?|diners|guests)", guests)
    take(r"for (\d+)(?! (?:minutes?|mins?|rs))", guests)
    take(r"(\d+) (?:minutes?|mins?)", lambda m: setattr(p, "max_eta", int(m[1])))
    take(
        r"(?:rating|rated|stars?) (?:above |of )?(\d(?:\.\d)?)",
        lambda m: setattr(p, "min_rating", float(m[1])),
    )
    take(r"(?:spice|heat)(?: level)? (\d)", lambda m: setattr(p, "spice_level", int(m[1])))
    take(r"from ([a-z ]+? \d+)", lambda m: setattr(p, "restaurant_name", m[1]))
    take(r"([rd] \d{3,4})", lambda m: setattr(p, "query", m[1].replace(" ", "").upper()))

    def money(m):
        value = int(m[2])
        op = m[1]
        if op in ("around", "about", "roughly", "approx"):
            p.target_price = value
            p.operator = "around"
        elif op in ("minimum", "at least", "above", "over"):
            p.min_price = value + int(op in ("above", "over"))
            p.operator = "gte"
        else:
            strict = op in ("under", "below", "less than") or "se kam" in m[0]
            p.budget = max(0, value - int(strict))
            p.operator = "lt" if strict else "lte"

    def interval(m):
        p.min_price = int(m[1])
        p.budget = int(m[2])
        p.operator = "range"

    if not take(
        r"(?:between |from )?(?:rs )?(\d+) (?:and|to|se) (?:rs )?(\d+)(?: ke beech)?", interval
    ):
        if not take(
            r"(around|about|roughly|approx|maximum|minimum|at least|above|over|under|below|less than|up to|at most|within|budget(?: of| is)?|max|rs) (?:rs )?(\d+)(?: rs)?(?: se kam)?",
            money,
        ):
            take(
                r"()(\d+) (?:rs(?: se kam)?|ke andar|se kam|tak|only|per person|per item|each)",
                money,
            )
    if p.budget is not None:
        if re.search("per person|per head|each person", p.normal):
            p.scope = "person"
            p.budget *= p.people
        elif re.search(r"per item|per dish|\beach\b", p.normal):
            p.scope = "item"
            p.max_price = p.budget
            p.budget = None
    explicit = take(r"(\d+)", lambda m: setattr(p, "quantity", int(m[1])))
    p.explicit_qty = bool(explicit)
    if (explicit and (int(explicit[1]) > 20 or int(explicit[1]) < 1)) or re.search(r"\b\d+\b", t):
        p.ambiguous = True
        p.quantity = 1


TAGS = {
    "sweet": "sweet dessert",
    "mithai": "sweet dessert indian_sweets",
    "chocolate": "chocolate dessert sweet",
    "cold": "cold",
    "savoury": "savoury",
    "salty": "salty",
    "cheesy": "cheesy",
    "crispy": "crispy",
    "crunchy": "crunchy",
    "sour": "sour",
    "tangy": "tangy",
    "snack": "snack",
    "breakfast": "breakfast",
    "main course": "main",
    "filling": "filling",
    "light meal": "light",
    "bakery": "bakery",
    "ice cream": "ice_cream",
    "beverages?": "beverage",
    "drinks?": "beverage",
    "juice": "beverage",
    "coffee": "beverage",
    "tea": "beverage",
}
DISHES = sorted(
    set(BASE)
    | {"chicken biryani", "veg biryani"}
    | set(
        "paneer biryani dosa upma vada idli rice noodles chicken salad thali roll pizza burger prawn dal paratha jamun chaat chole mutton fish brownie methi jalebi sandwich cake custard chikki pasta samosa momos kheer curry seafood".split()
    ),
    key=len,
    reverse=True,
)
