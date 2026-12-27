import asyncio
import json
import logging
import mimetypes
from collections import Counter
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import delete, func, or_, select
from sqlalchemy.exc import IntegrityError
from starlette.routing import Route

from . import auth
from . import catalog as cat
from . import commerce as shop
from . import schemas as s
from .catalog import Fault, fields, require
from .conversations import routes as conversation_routes
from .db import (
    ORIGIN,
    PROD,
    ROOT,
    Cart,
    Dish,
    Event,
    Favorite,
    Member,
    Profile,
    Purchase,
    Restaurant,
    Schedule,
    Session,
    User,
    key,
    now,
    transaction,
)
from .mcp_server import actor, server, transport
from .service import run
from .worker import worker


@asynccontextmanager
async def lifespan(app):
    async with server.session_manager.run():
        task = asyncio.create_task(worker())
        try:
            yield
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)


app = FastAPI(
    title="Twiggy Commerce",
    lifespan=lifespan,
    debug=False,
    openapi_url=None if PROD else "/openapi.json",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[ORIGIN],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-Twiggy"],
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("mcp").setLevel(logging.WARNING)
hits = Counter()


def error(code, status):
    return JSONResponse(
        {"ok": False, "code": code},
        status_code=status,
        headers={"WWW-Authenticate": "Bearer"} if status == 401 else {},
    )


@app.exception_handler(Fault)
async def fault(_, e):
    return error(e.code, e.status)


@app.exception_handler(RequestValidationError)
async def invalid(_, e):
    return error("INVALID_INPUT", 422)


@app.middleware("http")
async def protect(req: Request, call_next):
    path = req.url.path
    origin = req.headers.get("origin")
    if path.startswith(("/api", "/mcp")):
        if origin and origin != ORIGIN:
            return error("ORIGIN_DENIED", 403)
        length = req.headers.get("content-length", "0")
        if not length.isdecimal() or len(length) > 10 or int(length) > 65536:
            return error("TOO_LARGE", 413)
        if (
            req.method not in ("GET", "HEAD", "OPTIONS")
            and req.cookies.get("twiggy")
            and not req.headers.get("authorization")
            and req.headers.get("x-twiggy") != "1"
        ):
            return error("CSRF", 403)
        bucket = now() // 60
        if bucket != getattr(app.state, "bucket", 0):
            hits.clear()
            app.state.bucket = bucket
        route = (
            path
            if path in ["/api/login", "/api/signup", "/api/eval/token", "/api/chat"]
            else "general"
        )
        who = (req.client.host if req.client else "", route)
        hits[who] += 1
        if hits[who] > {
            "/api/login": 20,
            "/api/signup": 20,
            "/api/eval/token": 120,
            "/api/chat": 90,
        }.get(route, 1800):
            return error("RATE_LIMIT", 429)
    if path.startswith("/mcp"):
        if path != "/mcp":
            return error("NOT_FOUND", 404)
        try:
            session = await asyncio.to_thread(auth.identity, bearer(req), "bearer")
        except Fault:
            return error("INVALID_TOKEN", 401)
        actor.set(session.owner)
    resp = await call_next(req)
    resp.headers.update(
        {
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer",
            "X-Frame-Options": "DENY",
            "Cache-Control": "no-store",
            "X-Accel-Buffering": "no",
        }
    )
    if PROD:
        resp.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'"
        )
    if path.startswith("/assets/") and resp.status_code == 200:
        resp.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    return resp


def bearer(req):
    prefix, _, token = req.headers.get("authorization", "").partition(" ")
    require(prefix.lower() == "bearer" and token, "INVALID_TOKEN", 401)
    return token


def current(req: Request):
    if "authorization" in req.headers:
        return auth.identity(bearer(req), "bearer")
    return auth.identity(req.cookies.get("twiggy", ""), "browser")


def owner(session=Depends(current)):
    return session.owner


uid = Depends(owner)


def cookie(response, token):
    response.set_cookie("twiggy", token, httponly=True, secure=PROD, samesite="lax", max_age=86400)
    return {"ok": True}


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/ready")
def ready():
    with transaction() as db:
        counts = [db.scalar(select(func.count()).select_from(m)) for m in (Restaurant, Dish)]
        require(counts == [120, 3000], "NOT_SEEDED", 503)
        return {"counts": counts}


@app.post("/api/eval/token")
def evaluator(p: s.ProfileData):
    with transaction() as db:
        return {"token": auth.create(db, p)}


@app.post("/api/signup", status_code=201)
def signup(data: s.Signup, response: Response):
    try:
        with transaction() as db:
            return cookie(response, auth.create(db, data.profile, data))
    except IntegrityError:
        raise Fault("EMAIL_TAKEN") from None


@app.post("/api/login")
def login(data: s.Login, response: Response):
    with transaction() as db:
        return cookie(response, auth.login(db, data))


@app.post("/api/logout")
def logout(response: Response, session=Depends(current)):
    with transaction() as db:
        db.execute(delete(Session).where(Session.id == session.id))
    response.delete_cookie("twiggy")
    return {"ok": True}


@app.post("/api/token")
def token(session=Depends(current)):
    require(session.kind == "browser", "LOGIN_REQUIRED", 403)
    with transaction() as db:
        return {"token": auth.issue(db, session.owner, "bearer")}


@app.get("/api/me")
def me(u=uid):
    with transaction() as db:
        user = db.get(User, u)
        return dict(name=user.name, role=user.role, profile=fields(db.get(Profile, u), "id"))


@app.put("/api/profile")
def update(p: s.ProfileData, u=uid):
    with transaction() as db:
        carts = list(
            db.scalars(
                select(Cart)
                .where(or_(Cart.owner == u, Cart.id.in_(select(Member.cart).filter_by(owner=u))))
                .order_by(Cart.id)
                .with_for_update()
            )
        )
        for k, v in p.model_dump().items():
            setattr(db.get(Profile, u), k, v)
        for c in carts:
            shop.touch(c)
        return {"issues": [issue for c in carts for issue in shop.basket(db, c, u)["issues"]]}


@app.post("/api/restaurants/search")
def search(data: s.Search, session=Depends(current)):
    return run(session.owner, "search_restaurants", scoped(session, data, None))


@app.get("/api/restaurants/{rid}")
@app.get("/api/restaurants/{rid}/menu")
def menu(rid: str, session=Depends(current)):
    return run(
        session.owner,
        "get_menu",
        {"restaurant_id": rid},
        guards=(session.state or {}).get("limits"),
    )


@app.get("/api/dishes/{did}")
def dish(did: str, u=uid):
    with transaction() as db:
        d = db.get(Dish, did)
        require(d, "DISH_NOT_FOUND", 404)
        return cat.menu(db, u, d.restaurant_id, did)["dishes"][0]


@app.get("/api/cart")
def cart(group: str | None = None, u=uid):
    return run(u, "view_cart", group=group)


@app.post("/api/cart")
def edit(data: s.Edit, group: str | None = None, session=Depends(current)):
    return run(session.owner, "add_to_cart", scoped(session, data, group), group=group)


def scoped(session, data, group):
    # A search never writes cart rules. Carry the session limits into the next explicit write.
    from .agent import stricter

    args = data.model_dump()
    if not group:
        args.update(stricter(dict(session.state or {}), data))
    return args


@app.post("/api/orders/preview")
def preview(data: s.Limits, group: str | None = None, session=Depends(current)):
    return run(session.owner, "preview_order", scoped(session, data, group), group=group)


@app.post("/api/orders")
def place(data: s.Place, session=Depends(current)):
    return run(
        session.owner, "place_order", data.model_dump(), guards=(session.state or {}).get("limits")
    )


@app.post("/api/orders/reject")
def reject(data: s.Place, u=uid):
    return run(u, "preview_order", {"reject_id": data.confirmation_id})


@app.get("/api/orders")
def history(u=uid):
    with transaction() as db:
        return [
            shop.details(db, o)
            for o in db.scalars(
                select(Purchase).filter_by(owner=u).order_by(Purchase.created.desc()).limit(50)
            )
        ]


@app.get("/api/orders/{oid}")
def track(oid: str, u=uid):
    return run(u, "track_order", {"order_id": oid})


@app.post("/api/orders/{oid}/cancel")
def cancel(oid: str, u=uid):
    return run(u, "cancel_order", {"order_id": oid})


@app.get("/api/favorites")
def favorites(u=uid):
    with transaction() as db:
        rows = []
        for target in db.scalars(select(Favorite.target).filter_by(owner=u)):
            x = db.get(Dish if target.startswith("D") else Restaurant, target)
            rows.append(
                dict(id=target, name=x.name, restaurant_id=getattr(x, "restaurant_id", target))
            )
        return rows


@app.post("/api/favorites/{target}")
def toggle(target: str, u=uid):
    with transaction() as db:
        require(db.get(Dish if target.startswith("D") else Restaurant, target), "NOT_FOUND", 404)
        old = db.get(Favorite, (u, target))
        if old:
            db.delete(old)
        else:
            db.add(Favorite(owner=u, target=target))
        return {"saved": not old}


@app.get("/api/memory")
def memory(u=uid):
    with transaction() as db:
        return cat.memories(db, u)


@app.delete("/api/memory")
def forget(u=uid):
    with transaction() as db:
        db.get(User, u).forget_before = now()
    return {"ok": True}


@app.get("/api/groups")
def groups(u=uid):
    with transaction() as db:
        return [
            {"id": c.id, "host": db.get(User, c.owner).name, "mine": c.owner == u}
            for c in db.scalars(
                select(Cart).where(
                    Cart.shared,
                    or_(Cart.owner == u, Cart.id.in_(select(Member.cart).filter_by(owner=u))),
                )
            )
        ]


@app.post("/api/groups")
def invite(data: s.Group, u=uid):
    with transaction() as db:
        c = db.scalar(select(Cart).filter_by(owner=u, shared=True).with_for_update())
        if not c:
            c = Cart(owner=u, shared=True)
            db.add(c)
            db.flush()
        link = key()
        c.invite = shop.digest(link)
        c.expires = now() + 1800
        c.budget = data.budget
        shop.touch(c)
        return dict(group=c.id, invite=link, expires=c.expires)


@app.put("/api/groups/{group}/lock")
def freeze(group: str, locked: bool, u=uid):
    with transaction() as db:
        c = shop.cart_for(db, u, group, True)
        if c.locked != locked:
            c.locked = locked
            shop.touch(c)
        return {"locked": locked}


@app.post("/api/groups/join")
def join(data: s.Join, u=uid):
    with transaction() as db:
        c = db.scalar(
            select(Cart).filter_by(invite=shop.digest(data.invite), shared=True).with_for_update()
        )
        require(c and c.expires > now(), "INVALID_INVITATION")
        require(not c.locked, "GROUP_LOCKED")
        require(db.get(Profile, c.owner).city == db.get(Profile, u).city, "CITY_MISMATCH")
        if c.owner != u and not db.get(Member, (c.id, u)):
            db.add(Member(cart=c.id, owner=u))
            shop.touch(c)
        return {"group": c.id}


@app.delete("/api/groups/{group}")
def revoke(group: str, member: str | None = None, u=uid):
    with transaction() as db:
        c = shop.cart_for(db, u, group, True)
        require(not member or not c.locked, "GROUP_LOCKED")
        c.invite = None
        if member and member != u:
            db.execute(delete(Member).filter_by(cart=group, owner=member))
            db.execute(delete(shop.Line).filter_by(cart=group, owner=member))
        shop.touch(c)
        return {"ok": True}


@app.post("/api/schedules")
def schedule(data: s.Timing, session=Depends(current)):
    u = session.owner
    with transaction() as db:
        c = shop.cart_for(db, u)
        shop.tighten(c, s.Limits(**(session.state or {}).get("limits", {})))
        current_cart = shop.basket(db, c, u, True)
        require(
            now() < data.due < now() + 2592000 and current_cart["items"],
            "INVALID_SCHEDULE",
        )
        db.add(Schedule(owner=u, version=c.version, due=data.due))
        return {"ok": True}


@app.get("/api/schedules")
def schedules(u=uid):
    with transaction() as db:
        return [
            fields(x, "owner")
            for x in db.scalars(
                select(Schedule).filter_by(owner=u).order_by(Schedule.due.desc()).limit(10)
            )
        ]


@app.get("/api/activity")
def activity(u=uid):
    with transaction() as db:
        return [
            fields(x, "owner", "id", "metrics")
            for x in db.scalars(
                select(Event).filter_by(owner=u).order_by(Event.created.desc()).limit(50)
            )
        ]


def local_reports():
    """Only aggregate fields, from known files, after admin authorization."""
    if PROD:
        return []
    summaries = []
    for report_name in (
        "acceptance/intents-gemini-dinner",
        "acceptance/intents-local-dinner",
        "compact/intents-gemini-dinner",
        "review/intents-local-dinner",
        "review/intents-local",
    ):
        try:
            info = json.loads(
                (ROOT / "evals/results" / (report_name + ".json")).read_text(encoding="utf8")
            )["summary"]
            summaries.append(
                dict(
                    mode="gemini" if "gemini" in report_name else "local",
                    clock="19:00 IST (controlled)"
                    if report_name.endswith("dinner")
                    else "wall time",
                    **{
                        k: int(info[k])
                        for k in ("cases", "passed", "unsafe_cases", "mean_ms", "fallbacks")
                    },
                )
            )
        except (OSError, ValueError, TypeError, KeyError, OverflowError):
            continue
    return summaries


@app.get("/api/dashboard")
def dashboard(u=uid):
    with transaction() as db:
        require(db.get(User, u).role == "admin", "FORBIDDEN", 403)
        rows = list(db.scalars(select(Event).order_by(Event.created.desc()).limit(5000)))
        metrics = [r.metrics for r in rows if r.action == "chat" and r.metrics]
        n = len(metrics)

        def total(k):
            return sum(m.get(k) or 0 for m in metrics)

        return dict(
            requests=n,
            successful=total("success"),
            failed=n - total("success"),
            calls=total("calls"),
            average_calls=total("calls") / max(n, 1),
            latency=total("ms") / max(n, 1),
            tokens=total("tokens"),
            cost=total("cost") if n and all(m.get("cost") is not None for m in metrics) else None,
            errors=Counter(r.code for r in rows if r.code),
            recent=[r.code for r in rows if r.code][:12],
            evaluations=[r.metrics for r in rows if r.action == "evaluation"][:10]
            or local_reports(),
        )


def changes(u, group):
    with transaction() as db:
        c = shop.cart_for(db, u, group)
        orders = [
            (o.id, o.status)
            for o in db.scalars(
                select(Purchase).filter_by(owner=u).order_by(Purchase.created.desc()).limit(10)
            )
        ]
        jobs = [
            j.id
            for j in db.scalars(
                select(Schedule).where(Schedule.owner == u, Schedule.result.is_not(None)).limit(50)
            )
        ]
        return json.dumps(dict(cart=c.version, orders=orders, jobs=jobs))


@app.get("/api/events")
async def events(req: Request, group: str | None = None, session=Depends(current)):
    first = await asyncio.to_thread(changes, session.owner, group)

    async def stream():
        last = None
        for index in range(60):
            if await req.is_disconnected():
                break
            try:
                await asyncio.to_thread(current, req)
                data = (
                    first if not index else await asyncio.to_thread(changes, session.owner, group)
                )
            except Fault:
                break
            if data != last:
                yield "data: " + data + "\n\n"
            elif index % 10 == 0:
                yield ": ping\n\n"
            last = data
            await asyncio.sleep(2)

    return StreamingResponse(stream(), media_type="text/event-stream")


app.include_router(conversation_routes(current))


@app.post("/api/chat")
async def chat(data: s.Chat, session=Depends(current)):
    from .chat import stream

    return StreamingResponse(stream(session, data), media_type="application/x-ndjson")


app.router.routes.append(Route("/mcp", transport, methods=["GET", "POST", "DELETE"]))
dist = ROOT / "frontend/dist"
if dist.exists():
    mimetypes.add_type("image/webp", ".webp")
    if (dist / "dishes").is_dir():
        app.mount("/dishes", StaticFiles(directory=dist / "dishes"))
    app.mount("/assets", StaticFiles(directory=dist / "assets"))

    @app.get("/{path:path}", include_in_schema=False)
    def web(path: str):
        if path.startswith(("api/", "mcp/")):
            raise Fault("NOT_FOUND", 404)
        return FileResponse(dist / ("genie.svg" if path == "genie.svg" else "index.html"))
