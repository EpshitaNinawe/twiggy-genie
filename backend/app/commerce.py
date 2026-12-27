"""Write operations run inside one caller-owned transaction."""

import hashlib
from collections import Counter

from sqlalchemy import delete, select

from .catalog import (
    DIETS,
    Fault,
    cap,
    card,
    conflict,
    exceeds,
    fields,
    position,
    require,
)
from .db import (
    STEP,
    TTL,
    Cart,
    Confirmation,
    Dish,
    Item,
    Line,
    Member,
    Profile,
    Purchase,
    Restaurant,
    Transition,
    User,
    key,
    now,
)
from .schemas import Limits


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def cart_for(db, uid, group=None, host=False):
    where = (Cart.id == group) & Cart.shared if group else (Cart.owner == uid) & ~Cart.shared
    c = db.scalar(select(Cart).where(where).with_for_update())
    require(
        c and (c.owner == uid or (not host and db.get(Member, (c.id, uid)))), "CART_NOT_FOUND", 404
    )
    return c


def touch(c):
    c.version += 1
    c.updated = now()


def people(db, c):
    return [
        c.owner,
        *db.scalars(select(Member.owner).where(Member.cart == c.id).order_by(Member.owner)),
    ]


def tighten(c, limits):
    old = Limits(**c.rules)
    merged = Limits(
        diet=min(old.diet or "nonveg", limits.diet or "nonveg", key=DIETS.index),
        budget=cap(old.budget, limits.budget),
        allergens=sorted(set(old.allergens + limits.allergens)),
        max_eta=cap(old.max_eta, limits.max_eta),
    )
    if merged.model_dump() != c.rules:
        c.rules = merged.model_dump()
        touch(c)


def basket(db, c, uid, validate=False):
    profiles = [db.get(Profile, x) for x in people(db, c)]
    host = profiles[0]
    limits = Limits(**c.rules)
    point = position(db, host)
    budget = cap(host.budget, limits.budget, c.budget)
    items = []
    bill = Counter()
    errors = []
    rows = db.execute(
        select(Line, Dish, Restaurant)
        .join(Dish, Line.dish == Dish.id)
        .join(Restaurant)
        .where(Line.cart == c.id)
        .order_by(Line.owner, Line.dish)
        .with_for_update(read=True, of=[Dish, Restaurant])
    )
    for line, d, r in rows:
        data = card(r, d, host, point, limits)
        if data["reason"]:
            errors.append(data["reason"])
        for p in profiles:
            issue = conflict(d, p, limits)
            if issue:
                errors.append(issue)
                data.update(eligible=False, reason=issue)
            if p.city != host.city:
                errors.append("CITY_MISMATCH")
        amount = d.price * line.quantity
        bill[line.owner] += amount
        items.append(
            dict(
                data,
                quantity=line.quantity,
                amount=amount,
                owner=line.owner,
                mine=line.owner == uid,
            )
        )
    if len({i["restaurant_id"] for i in items}) > 1:
        errors.append("RESTAURANT_CHANGE_REQUIRED")
    total = sum(bill.values())
    if exceeds(total, budget) or any(exceeds(bill[p.id], p.budget) for p in profiles):
        errors.append("BUDGET_EXCEEDED")
    if validate and errors:
        raise Fault(errors[0])
    return dict(
        cart_id=c.id,
        version=c.version,
        items=items,
        subtotal=total,
        total=total,
        eta=max((i["eta"] for i in items), default=0),
        budget=budget,
        issues=sorted(set(errors)),
        host=c.owner == uid,
        shared=c.shared,
        locked=c.locked,
        diet=min([p.diet for p in profiles] + [limits.diet or "nonveg"], key=DIETS.index),
        allergens=sorted(set(limits.allergens + [x for p in profiles for x in p.allergens]))
        if not c.shared
        else [],
        participants=[
            dict(id=p.id, name=db.get(User, p.id).name, amount=bill[p.id]) for p in profiles
        ],
    )


def edit(db, uid, e, group=None):
    c = cart_for(db, uid, group)
    require(e.version is None or c.version == e.version, "CART_CHANGED")
    require(not c.locked, "GROUP_LOCKED")
    op = e.operation
    if op in ("restrict", "reset_empty"):
        require(not group, "INVALID_INPUT", 422)
        if op == "restrict":
            tighten(c, e)
        elif not db.scalar(select(Line).filter_by(cart=c.id)):
            c.rules = {}
            touch(c)
        return basket(db, c, uid)

    def add(did, n):
        d = db.get(Dish, did)
        require(d, "DISH_NOT_FOUND", 404)
        line = db.get(Line, (c.id, uid, did))
        if line:
            require(line.quantity + n <= 20, "INVALID_QUANTITY", 422)
            line.quantity += n
        else:
            db.add(Line(cart=c.id, owner=uid, dish=did, quantity=n))

    if op == "clear":
        require(c.owner == uid, "HOST_REQUIRED", 403)
        db.execute(delete(Line).where(Line.cart == c.id))
        c.rules = {}
    elif op == "repeat":
        order = owned(db, uid, e.order_id)
        require(not basket(db, c, uid)["items"], "CLEAR_CART_FIRST")
        for i in db.scalars(select(Item).filter_by(order_id=order.id)):
            add(i.dish, i.snapshot["quantity"])
    elif op == "add":
        add(e.dish_id, e.quantity)
    else:
        line = db.get(Line, (c.id, uid, e.dish_id))
        require(line, "ITEM_NOT_FOUND", 404)
        if op == "remove":
            db.delete(line)
        elif op == "replace":
            db.delete(line)
            db.flush()
            add(e.replace_id, e.quantity)
        else:
            n = (
                e.quantity
                if op == "set"
                else line.quantity + (1 if op == "increase" else -1) * e.quantity
            )
            require(1 <= n <= 20, "INVALID_QUANTITY", 422)
            line.quantity = n
    if op != "clear":
        tighten(c, e)
    touch(c)
    db.flush()
    result = basket(db, c, uid, op not in ("clear", "remove", "decrease"))
    if not result["items"]:
        c.rules = {}
    return result


def snapshot(db, c):
    data = basket(db, c, c.owner, True)
    require(data["items"], "EMPTY_CART")
    p = db.get(Profile, c.owner)
    data.update(address=p.address.strip() or p.city, city=p.city)
    return data


def preview(db, uid, limits, group=None):
    c = cart_for(db, uid, group, True)
    tighten(c, limits)
    data = snapshot(db, c)
    token = key()
    expires = now() + TTL
    db.add(
        Confirmation(
            id=digest(token),
            owner=uid,
            cart=c.id,
            version=c.version,
            snapshot=data,
            expires=expires,
        )
    )
    return dict(
        data,
        confirmation_id=token,
        expires=expires,
        additional_confirmation_required=data["total"] > 2000,
    )


def verify(db, uid, token):
    cid = digest(token)
    cart = db.scalar(select(Confirmation.cart).filter_by(id=cid, owner=uid))
    require(cart, "INVALID_CONFIRMATION")
    c = db.scalar(select(Cart).filter_by(id=cart, owner=uid).with_for_update())
    proof = db.scalar(select(Confirmation).filter_by(id=cid, owner=uid).with_for_update())
    require(c and proof.used is None, "INVALID_CONFIRMATION")
    require(proof.expires > now(), "CONFIRMATION_EXPIRED")
    require(proof.version == c.version, "CART_CHANGED")
    return c, proof


def place(db, uid, request, reject=False, guards=None):
    c, proof = verify(db, uid, request.confirmation_id)
    if reject:
        proof.used = now()
        return {"rejected": True}
    data = snapshot(db, c)
    if guards and not c.shared:
        # A later search may have added session constraints without editing this cart.
        limits = Limits(**guards)
        require(not exceeds(data["total"], limits.budget), "BUDGET_EXCEEDED")
        require(not exceeds(data["eta"], limits.max_eta), "ETA_EXCEEDED")
        for item in data["items"]:
            reason = conflict(db.get(Dish, item["dish_id"]), db.get(Profile, uid), limits)
            if reason:
                raise Fault(reason)
    require(data == proof.snapshot, "CART_CHANGED")
    if data["total"] > 2000:
        if not proof.challenge:
            nonce = key()
            proof.challenge = digest(nonce)
            return dict(
                ok=False,
                code="ADDITIONAL_CONFIRMATION_REQUIRED",
                challenge=nonce,
                total=data["total"],
            )
        require(
            request.challenge and digest(request.challenge) == proof.challenge,
            "ADDITIONAL_CONFIRMATION_REQUIRED",
        )
    proof.used = now()
    order = Purchase(
        owner=uid,
        restaurant_id=data["items"][0]["restaurant_id"],
        address=data["address"],
        total=data["total"],
        eta=data["eta"],
        status="PLACED",
        confirmation=proof.id,
    )
    db.add(order)
    db.flush()
    for i in data["items"]:
        db.add(Item(order_id=order.id, dish=i["dish_id"], snapshot=i))
    db.add(Transition(order_id=order.id, status=order.status))
    db.execute(delete(Line).where(Line.cart == c.id))
    c.rules = {}
    touch(c)
    c.locked = False
    return details(db, order)


STATES = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"]


def owned(db, uid, oid):
    order = db.scalar(select(Purchase).filter_by(id=oid, owner=uid).with_for_update())
    require(order, "ORDER_NOT_FOUND", 404)
    return order


def details(db, o):
    return dict(
        fields(o, "id", "owner", "confirmation"),
        order_id=o.id,
        items=[x.snapshot for x in db.scalars(select(Item).filter_by(order_id=o.id))],
        history=[
            fields(x, "order_id")
            for x in db.scalars(
                select(Transition).filter_by(order_id=o.id).order_by(Transition.created)
            )
        ],
    )


def advance(db, o, cancel=False):
    while o.status in STATES[:-1] and o.updated + STEP <= now():
        o.status = STATES[STATES.index(o.status) + 1]
        o.updated += STEP
        db.add(Transition(order_id=o.id, status=o.status, created=o.updated))
    if cancel:
        require(o.status in STATES[:2], "CANCELLATION_NOT_ALLOWED")
        o.status = "CANCELLED"
        o.updated = now()
        db.add(Transition(order_id=o.id, status=o.status))


def track(db, uid, oid=None, cancel=False):
    if not oid:
        require(not cancel, "ORDER_NOT_FOUND", 404)
        oid = db.scalar(select(Purchase.id).filter_by(owner=uid).order_by(Purchase.created.desc()))
    o = owned(db, uid, oid)
    advance(db, o, cancel)
    return details(db, o)
