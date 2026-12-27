from sqlalchemy import select

from . import catalog as cat
from . import commerce as shop
from .db import Event, Purchase, User, transaction
from .schemas import Edit, Limits, Place, Search


def perform(db, uid, name, a, group, guards=None):
    match name:
        case "search_restaurants":
            return cat.search(db, uid, Search(**a))
        case "get_menu":
            return cat.menu(db, uid, a["restaurant_id"], limits=Limits(**(guards or {})))
        case "view_cart":
            result = shop.basket(db, shop.cart_for(db, uid, group), uid)
            if a.get("memory"):
                user = db.get(User, uid)
                orders = db.scalars(
                    select(Purchase)
                    .where(
                        Purchase.owner == uid,
                        Purchase.created > user.forget_before,
                        Purchase.status != "CANCELLED",
                    )
                    .order_by(Purchase.created.desc())
                    .limit(30)
                )
                result.update(
                    memory=cat.memories(db, uid),
                    previous=[
                        {
                            k: v
                            for k, v in shop.details(db, o).items()
                            if k in ("order_id", "created", "items")
                        }
                        for o in orders
                    ],
                )
            return result
        case "add_to_cart":
            return shop.edit(db, uid, Edit(**a), group)
        case "preview_order":
            if a.get("reject_id"):
                return shop.place(db, uid, Place(confirmation_id=a["reject_id"]), True)
            return shop.preview(db, uid, Limits(**a), group)
        case "place_order":
            return shop.place(db, uid, Place(**a), guards=guards)
        case "track_order" | "cancel_order":
            return shop.track(db, uid, a.get("order_id"), name == "cancel_order")
    raise cat.Fault("INVALID_INPUT", 422)


def run(uid, name, args=None, source="rest", group=None, guards=None):
    a = args or {}
    action = a.get("operation", "add") if name == "add_to_cart" else name
    try:
        with transaction() as db:
            data = {"ok": True, **perform(db, uid, name, a, group, guards)}
            if name in ("add_to_cart", "place_order", "preview_order", "cancel_order"):
                db.add(Event(owner=uid, action=action, source=source, code=data.get("code")))
            return data
    except cat.Fault as e:
        with transaction() as db:
            db.add(Event(owner=uid, source=source, action=action, code=e.code))
        raise
