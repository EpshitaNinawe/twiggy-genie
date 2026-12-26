"""Session persistence and streamed public events, separate from the agent."""

import asyncio
import json
import os
import time

from sqlalchemy import delete

from .agent import Blocked, respond
from .auth import issue
from .client import connect
from .commerce import digest
from .db import Event, Session, transaction

active = set()


def begin(s):
    with transaction() as db:
        return issue(db, s.owner, "bearer")


def finish(s, state, token, metrics):
    with transaction() as db:
        db.execute(delete(Session).filter_by(id=digest(token)))
        row = db.get(Session, s.id)
        if row:
            row.state = state
        db.add(Event(owner=s.owner, action="chat", source="genie", metrics=metrics))


async def stream(s, data):
    if s.id in active:
        yield '{"type":"error","code":"CHAT_BUSY"}\n'
        return
    active.add(s.id)
    events = asyncio.Queue()

    def send(kind, **kw):
        events.put_nowait(dict(type=kind, **kw))

    async def turn():
        start = time.monotonic()
        metrics = dict(calls=0, success=True, provider="local", tokens=None, cost=None)
        state = s.state or {}
        token = None
        try:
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
        except Exception:
            metrics["success"] = False
            send("error", code="AGENT_UNAVAILABLE")
        finally:
            metrics["ms"] = round(1000 * (time.monotonic() - start))
            try:
                if token:
                    await asyncio.to_thread(finish, s, state, token, metrics)
            finally:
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
