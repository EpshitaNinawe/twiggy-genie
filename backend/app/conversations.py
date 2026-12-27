"""Account-owned chat history. Store readable snapshots, never replay tool events."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select

from .catalog import require
from .db import ChatTurn, Conversation, Session, now, transaction

PAGE = 30
active = set()


def browser(session):
    require(session.kind == "browser", "LOGIN_REQUIRED", 403)


def current_row(db, session):
    row = db.get(Session, session.id, with_for_update=True)
    require(row and row.owner == session.owner and row.expires > now(), "INVALID_TOKEN", 401)
    return row


def owned(db, session, cid, lock=False):
    query = select(Conversation).filter_by(owner=session.owner, id=cid)
    thread = db.scalar(query.with_for_update() if lock else query)
    require(thread, "CHAT_NOT_FOUND", 404)
    return thread


def check_turn(session, data):
    """Detect another tab switching threads before any commerce tool is run."""
    if session.kind != "browser" or data.reset:
        return
    with transaction() as db:
        row = current_row(db, session)
        state = row.state or {}
        cid = state.get("chat_id")
        if "chat_id" in data.model_fields_set:
            require(
                data.chat_id == cid and (data.chat_version or 0) == state.get("chat_version", 0),
                "CHAT_CHANGED",
            )
        if cid:
            thread = owned(db, session, cid)
            require(thread.version == state.get("chat_version"), "CHAT_CHANGED")
        require(state == (session.state or {}), "CHAT_CHANGED")


def summarize(kind, payload):
    """Only keep display facts. Never save addresses, identifiers or approval challenges."""
    data = payload.get("data")
    if kind in ("choices", "comparison"):
        return [f"{d['name']} · {d['restaurant']} · ₹{d['price']}" for d in data]
    if kind == "meals":
        return [
            ", ".join(d["name"] for d in bundle["dishes"]) + f" · ₹{bundle['total']}"
            for bundle in data
        ]
    if kind in ("preview", "cart", "order") and isinstance(data, dict):
        return [
            f"{d['quantity']} × {d['name']} · ₹{d['amount']}" for d in data.get("items", [])
        ] + [f"{kind.title()} · ₹{data['total']}"]
    if kind == "error":
        return [payload["code"].replace("_", " ").lower()]
    return []


def save(db, row, state, data, text, notes):
    if data.reset:
        return
    previous = row.state or {}
    cid = previous.get("chat_id")
    if cid:
        thread = db.scalar(
            select(Conversation).filter_by(id=cid, owner=row.owner).with_for_update()
        )
        if not thread or thread.version != previous.get("chat_version"):
            # Never recreate a deleted thread or overwrite a newer branch.
            state.clear()
            return
    else:
        thread = Conversation(owner=row.owner, title=" ".join(data.message.split())[:90] or "Chat")
        db.add(thread)
        db.flush()
    thread.version += 1
    thread.updated = now()
    thread.context = {
        k: state[k] for k in ("limits", "filters", "choices", "quantity", "people") if k in state
    }
    db.add(
        ChatTurn(
            conversation=thread.id,
            position=thread.version,
            message=data.message,
            reply=text,
            notes=list(dict.fromkeys(notes)),
        )
    )
    state.update(chat_id=thread.id, chat_version=thread.version)


def transcript(db, thread, before=None):
    query = select(ChatTurn).filter_by(conversation=thread.id)
    if before is not None:
        query = query.where(ChatTurn.position < before)
    rows = list(db.scalars(query.order_by(ChatTurn.position.desc()).limit(PAGE)))
    return dict(
        id=thread.id,
        title=thread.title,
        version=thread.version,
        before=rows[-1].position if rows and rows[-1].position > 1 else None,
        turns=[
            dict(message=r.message, reply=r.reply, notes=r.notes, created=r.created)
            for r in reversed(rows)
        ],
    )


def routes(current):
    router = APIRouter(prefix="/api/chats")

    @router.get("")
    def recent(
        session=Depends(current), offset: int = Query(0, ge=0), q: str = Query("", max_length=90)
    ):
        browser(session)
        with transaction() as db:
            statement = select(
                Conversation.id, Conversation.title, Conversation.updated, Conversation.version
            ).filter_by(owner=session.owner)
            if q.strip():
                statement = statement.where(
                    Conversation.title.icontains(q.strip(), autoescape=True)
                )
            rows = list(
                db.execute(
                    statement.order_by(Conversation.updated.desc(), Conversation.id)
                    .offset(offset)
                    .limit(PAGE + 1)
                )
            )
            return dict(chats=[dict(r._mapping) for r in rows[:PAGE]], more=len(rows) > PAGE)

    @router.get("/current")
    def current_chat(session=Depends(current)):
        browser(session)
        cid = (session.state or {}).get("chat_id")
        if not cid:
            return None
        with transaction() as db:
            return transcript(db, owned(db, session, cid))

    @router.get("/{cid}")
    def earlier(cid: str, before: int = Query(gt=0), session=Depends(current)):
        browser(session)
        with transaction() as db:
            return transcript(db, owned(db, session, cid), before)

    @router.post("/{cid}/open")
    def resume(cid: str, session=Depends(current)):
        browser(session)
        require(session.id not in active, "CHAT_BUSY")
        with transaction() as db:
            row = current_row(db, session)
            thread = owned(db, session, cid, lock=True)
            row.state = dict(thread.context, chat_id=cid, chat_version=thread.version)
            return transcript(db, thread)

    @router.delete("/{cid}")
    def remove(cid: str, session=Depends(current)):
        browser(session)
        require(session.id not in active, "CHAT_BUSY")
        with transaction() as db:
            # Clear any other browser session still pointing to the removed thread.
            sessions = list(
                db.scalars(
                    select(Session)
                    .filter_by(owner=session.owner, kind="browser")
                    .order_by(Session.id)
                    .with_for_update()
                )
            )
            thread = owned(db, session, cid, lock=True)
            for row in sessions:
                if (row.state or {}).get("chat_id") == cid:
                    row.state = {}
            db.delete(thread)
            return {"ok": True}

    return router
