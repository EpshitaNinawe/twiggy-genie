"""Shared filter predicates for discovery and checkout."""

import itertools
import math
import os
from collections import Counter, defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo

import httpx
from sqlalchemy import func, select

from .db import Dish, Item, Profile, Purchase, Restaurant, User, now
from .food import fits, tags_for
from .schemas import Limits

IST = ZoneInfo("Asia/Kolkata")


class Fault(Exception):
    def __init__(self, code, status=409):
        self.code = code
        self.status = status
        super().__init__(code)


def require(condition, code, status=409):
    if not condition:
        raise Fault(code, status)


def fields(row, *omit):
    return {k.name: getattr(row, k.name) for k in row.__table__.columns if k.name not in omit}


def opened(r, at=None):
    start, end = r.open_hours.split("-")
    t = (at or datetime.now(IST)).strftime("%H:%M")
    return r.is_open and (start <= t < end if start < end else t >= start or t < end)


def position(db, p):
    if p.lat is not None:
        return (p.lat, p.lng)
    return tuple(
        db.execute(
            select(func.avg(Restaurant.lat), func.avg(Restaurant.lng)).where(
                Restaurant.city == p.city
            )
        ).one()
    )


def travel(r, point):
    a, b, c, d = map(math.radians, (r.lat, r.lng, *point))
    h = math.sin((a - c) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((b - d) / 2) ** 2
    return math.ceil(2 * 6371 * math.asin(math.sqrt(min(1, h))) * 60 / 24)


DIETS = ["jain", "veg", "eggetarian", "nonveg"]


def normalize(values):
    out = set()
    for v in values:
        a = v.strip().lower().replace(" ", "_").replace("-", "_")
        if a in ("nuts", "nut"):
            out.update(["peanut", "tree_nut"])
        else:
            out.add(
                {
                    "peanuts": "peanut",
                    "groundnut": "peanut",
                    "groundnuts": "peanut",
                    "tree_nuts": "tree_nut",
                    "treenuts": "tree_nut",
                    "treenut": "tree_nut",
                    "milk": "dairy",
                    "eggs": "egg",
                    "soya": "soy",
                    "wheat": "gluten",
                    "prawn": "shellfish",
                    "shrimp": "shellfish",
                }.get(a, a)
            )
    return out


def conflict(d, p, limits):
    if not d.available:
        return "DISH_UNAVAILABLE"
    diet = min(p.diet, limits.diet or "nonveg", key=DIETS.index)
    if (diet == "jain" and not d.jain_friendly) or d.veg_type not in {
        "veg": {"veg"},
        "jain": {"veg"},
        "eggetarian": {"egg", "veg"},
        "nonveg": {"egg", "veg", "nonveg"},
    }[diet]:
        return "DIET_CONFLICT"
    excluded = normalize(p.allergens + limits.allergens)
    if excluded:
        known = {"egg", "peanut", "tree_nut", "shellfish", "gluten", "dairy", "soy"}
        if d.allergens is None or excluded - known or normalize(d.allergens) - known:
            return "ALLERGEN_UNKNOWN"
        if excluded & (normalize(d.allergens) | ({"egg"} if d.veg_type == "egg" else set())):
            return "ALLERGEN_CONFLICT"


def cap(*values):
    return min((v for v in values if v is not None), default=None)


def exceeds(value, limit):
    return limit is not None and value > limit


def card(r, d, p, point, limits):
    eta = d.prep_minutes + travel(r, point)
    issue = conflict(d, p, limits)
    active = opened(r)
    if not active:
        issue = "RESTAURANT_CLOSED"
    elif r.city != p.city:
        issue = "CITY_MISMATCH"
    elif not issue and exceeds(d.price, cap(p.budget, limits.budget)):
        issue = "BUDGET_EXCEEDED"
    elif not issue and exceeds(eta, limits.max_eta):
        issue = "ETA_EXCEEDED"
    return dict(
        fields(d, "id", "available"),
        dish_id=d.id,
        tags=list(tags_for(d.name)),
        restaurant=r.name,
        cuisine=r.cuisine,
        restaurant_rating=r.rating,
        eta=eta,
        available=active and d.available,
        eligible=not issue,
        reason=issue,
    )


def menu(db, uid, rid, only=None, limits=None):
    r = db.get(Restaurant, rid)
    require(r, "RESTAURANT_NOT_FOUND", 404)
    p = db.get(Profile, uid)
    point = position(db, p)
    rows = db.scalars(select(Dish).filter_by(restaurant_id=rid).order_by(Dish.id))
    return dict(
        restaurant={**fields(r, "description"), "available": opened(r)},
        dishes=[card(r, d, p, point, limits or Limits()) for d in rows if not only or d.id == only],
    )


def memories(db, uid):
    since = db.get(User, uid).forget_before
    rows = db.scalars(
        select(Item)
        .join(Purchase)
        .where(Purchase.owner == uid, Purchase.status != "CANCELLED", Purchase.created > since)
    )
    data = [i.snapshot for i in rows]
    spend = list(
        db.scalars(
            select(Purchase.total).where(
                Purchase.owner == uid, Purchase.status != "CANCELLED", Purchase.created > since
            )
        )
    )
    return {
        "typical spend": {f"₹{round(sum(spend) / len(spend))}": len(spend)} if spend else {},
        **{
            k: dict(Counter(str(d[k]) for d in data).most_common(10))
            for k in ["name", "restaurant", "cuisine", "spice_level"]
        },
    }


weather_cache = {}


def context(db, p):
    hour = datetime.now(IST).hour
    meal = (
        "late night"
        if hour < 5 or hour >= 23
        else "breakfast"
        if 5 <= hour < 11
        else "lunch"
        if 11 <= hour < 16
        else "snacks"
        if 16 <= hour < 19
        else "dinner"
    )
    weather = None
    if os.getenv("WEATHER_ENABLED") == "true":
        if weather_cache.get(p.city, (0,))[0] < now():
            lat, lng = position(db, Profile(city=p.city))
            try:
                data = (
                    httpx.get(
                        "https://api.open-meteo.com/v1/forecast",
                        params={
                            "latitude": lat,
                            "longitude": lng,
                            "current": "temperature_2m,precipitation",
                        },
                        timeout=2,
                    )
                    .raise_for_status()
                    .json()["current"]
                )
                weather = (
                    "rain"
                    if data["precipitation"] > 0
                    else "hot"
                    if data["temperature_2m"] >= 32
                    else "cold"
                    if data["temperature_2m"] < 18
                    else "mild"
                )
            except (httpx.HTTPError, ValueError, KeyError, TypeError):
                pass
            weather_cache[p.city] = (now() + 900, weather)
        weather = weather_cache[p.city][1]
    return meal, weather


def course(name):
    return next((c for c in tags_for(name) if c in ("main", "starter", "dessert")), None)


def bundles(by_restaurant, s, budget):
    choices = []
    for dishes in by_restaurant.values():
        groups = [[d for d in dishes if course(d["name"]) == c] for c in s.courses]
        for combo in itertools.product(*groups):
            if len(set(x["dish_id"] for x in combo)) != len(combo):
                continue
            total = sum(x["price"] for x in combo) * s.quantity
            if not exceeds(total, budget):
                choices.append(
                    dict(
                        dishes=list(combo),
                        quantity=s.quantity,
                        total=total,
                        eta=max(x["eta"] for x in combo),
                    )
                )
    return sorted(choices, key=lambda x: (x["total"], x["eta"]))[:3]


def search(db, uid, s):
    p = db.get(Profile, uid)
    point = (s.lat, s.lng) if s.lat is not None else position(db, p)
    budget = cap(p.budget, s.budget)
    memory = memories(db, uid)
    meal, weather = context(db, p) if s.context else (None, None)
    themes = {
        "breakfast": "South Indian",
        "lunch": "North Indian",
        "snacks": "Street Food",
        "dinner": "Biryani",
        "late night": "Street Food",
        "rain": "Street Food",
        "hot": "Healthy",
        "cold": "North Indian",
    }
    grouped = defaultdict(list)
    alternatives = {}
    rows = (
        select(Restaurant, Dish)
        .join(Dish)
        .where(
            Restaurant.city == p.city,
            Restaurant.rating >= s.min_rating,
            Dish.price >= s.min_price,
            Dish.spice_level.between(s.min_spice, s.max_spice),
        )
        .order_by(Dish.id)
    )
    for r, d in db.execute(rows):
        if s.city and s.city != r.city or not opened(r) or conflict(d, p, s):
            continue
        if (
            s.spice_level is not None
            and s.spice_level != d.spice_level
            or exceeds(d.price, s.max_price)
        ):
            continue
        if not fits(d.name, s.tags, s.exclude):
            continue
        if (
            s.restaurant_name
            and s.restaurant_name.casefold() != r.name.casefold()
            and s.restaurant_name[-1:].isdigit()
        ):
            continue
        if any(
            q.casefold().strip() not in text.casefold()
            for q, text in [
                (s.query, " ".join([r.name, d.name, r.cuisine, d.id, r.id])),
                (s.cuisine, r.cuisine),
                (s.dish_name, d.name),
                (s.restaurant_name, r.name),
            ]
        ):
            continue
        item = card(r, d, p, point, s)
        over = exceeds(d.price * s.quantity, budget)
        slow = exceeds(item["eta"], s.max_eta)
        if over or slow:
            if slow and not over:
                alternatives["min_eta"] = min(alternatives.get("min_eta", 9999), item["eta"])
            if over and not slow:
                alternatives["min_budget"] = min(
                    alternatives.get("min_budget", 10**8), d.price * s.quantity
                )
            continue
        score = (
            r.rating
            + d.rating
            - 0.015 * item["eta"]
            - 0.0005 * d.price
            - (0.02 * abs(d.price * s.quantity - s.target_price) if s.target_price else 0)
            + 0.4 * (d.name in memory["name"])
            + 0.2 * (p.spice == d.spice_level)
            + 0.7 * (r.cuisine in [themes.get(meal), themes.get(weather)])
        )
        item["score"] = round(score, 3)
        grouped[r.id].append(item)

    def rank(d):
        return {
            "price": d["price"],
            "best": -d["score"],
            "rating": -d["restaurant_rating"],
            "eta": d["eta"],
        }[s.sort]

    matches = []
    for rid, items in grouped.items():
        best = min(items, key=rank)
        matches.append(
            dict(
                restaurant_id=rid,
                name=best["restaurant"],
                rating=best["restaurant_rating"],
                cuisine=best["cuisine"],
                matches=sorted(items, key=rank)[:4],
            )
        )
    matches.sort(key=lambda r: rank(r["matches"][0]))
    next_open = None
    if not matches:
        kitchens = list(db.scalars(select(Restaurant).filter_by(city=p.city, is_open=True)))
        if kitchens and not any(opened(r) for r in kitchens):
            starts = sorted(r.open_hours.split("-")[0] for r in kitchens)
            clock = datetime.now(IST).strftime("%H:%M")
            next_open = next((start for start in starts if start > clock), starts[0])
    start = (s.page - 1) * s.limit
    return dict(
        filters=dict(
            diet=min(p.diet, s.diet or "nonveg", key=DIETS.index),
            allergens=sorted(set(s.allergens + p.allergens)),
            budget=budget,
        ),
        restaurants=matches[start : start + s.limit],
        count=len(matches),
        next_open=next_open,
        alternatives=alternatives if not matches else {},
        meals=bundles(grouped, s, budget) if s.courses else [],
        meal=meal,
        weather=weather,
    )
