"""Session persistence and streamed public events, separate from the agent."""

import asyncio
import json
import os
import secrets
import time

from sqlalchemy import delete

from .agent import Blocked, respond
from .auth import issue
from .catalog import Fault
from .client import connect
from .commerce import digest
from .conversations import active, check_turn, save, summarize
from .db import Event, Session, transaction


def begin(s):
    with transaction() as db:
        return issue(db, s.owner, "bearer")


def finish(s, state, token, metrics, data, reply, notes):
    with transaction() as db:
        db.execute(delete(Session).filter_by(id=digest(token)))
        row = db.get(Session, s.id, with_for_update=True)
        if row and (row.state or {}) == (s.state or {}):
            if row.kind == "browser" and reply is not None:
                save(db, row, state, data, reply, notes)
            row.state = state
        db.add(Event(owner=s.owner, action="chat", source="genie", metrics=metrics))


async def stream(s, data):
    if s.id in active:
        yield '{"type":"error","code":"CHAT_BUSY"}\n'
        return
    active.add(s.id)
    try:
        await asyncio.to_thread(check_turn, s, data)
    except Fault as exc:
        active.discard(s.id)
        yield json.dumps(dict(type="error", code=str(exc))) + "\n"
        return
    except BaseException:
        active.discard(s.id)
        raise
    events = asyncio.Queue()
    notes = []
    parts = []
    from copy import deepcopy

    state = deepcopy(s.state or {})

    def send(kind, **kw):
        if kind in ("preview", "warning"):
            state["visible"] = kw["preview_ref"] = secrets.token_urlsafe(12)
        if s.kind == "browser":
            if kind == "text":
                parts.append(kw["text"])
            else:
                notes.extend(summarize(kind, kw))
        events.put_nowait(dict(type=kind, **kw))

    async def turn():
        start = time.monotonic()
        metrics = dict(
            language=data.language,
            requests=0,
            calls=0,
            success=True,
            provider="local",
            tokens=None,
            cost=None,
        )

        token = None
        completed = False
        try:
            if (
                s.kind == "browser"
                and state.get("pending")
                and (not data.preview_ref or data.preview_ref != state.get("visible"))
            ):
                state.pop("pending")
            state.pop("visible", None)
            token = await asyncio.to_thread(begin, s)
            async with asyncio.timeout(32):
                async with connect(
                    os.getenv("MCP_SERVER_URL", "http://127.0.0.1:8000/mcp"), token
                ) as client:
                    try:
                        if data.reset:
                            reply = await respond("/reset", state, client, send, metrics)
                        else:
                            reply = await respond(data.message, state, client, send, metrics)
                    except Blocked as e:
                        code = str(e)
                        send("error", code=code)
                        reply = (
                            code.replace("_", " ").capitalize()
                            + ". Review your cart or search for another option."
                        )
            send("text", text=reply)
            completed = True
        except Exception:
            metrics["success"] = False
            send("error", code="AGENT_UNAVAILABLE")
        finally:
            metrics["ms"] = round(1000 * (time.monotonic() - start))
            try:
                if token:
                    await asyncio.to_thread(
                        finish,
                        s,
                        state,
                        token,
                        metrics,
                        data,
                        "".join(parts) if completed else None,
                        notes,
                    )
            finally:
                if s.kind == "browser":
                    metrics.update(
                        chat_id=state.get("chat_id"), chat_version=state.get("chat_version", 0)
                    )
                send("end", **metrics)
                active.discard(s.id)

    task = asyncio.create_task(turn())
    try:
        while True:
            event = await events.get()
            yield json.dumps(event) + "\n"
            if event["type"] == "end":
                break
    finally:
        if not task.done():
            task.cancel()
        await asyncio.gather(task, return_exceptions=True)
