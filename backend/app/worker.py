import asyncio
import logging

from sqlalchemy import select

from .catalog import Fault, require
from .commerce import STATES, advance, cart_for, preview
from .db import PROD, STEP, Purchase, Schedule, now, transaction
from .schemas import Limits


def tick():
    with transaction() as db:
        for o in db.scalars(
            select(Purchase)
            .where(Purchase.status.in_(STATES[:-1]), Purchase.updated <= now() - STEP)
            .with_for_update(skip_locked=True)
        ):
            advance(db, o)
        for job in db.scalars(
            select(Schedule)
            .where(Schedule.due <= now(), Schedule.result.is_(None))
            .with_for_update(skip_locked=True)
        ):
            try:
                c = cart_for(db, job.owner)
                require(c.version == job.version, "CART_CHANGED")
                job.result = preview(db, job.owner, Limits())
            except Fault as e:
                job.result = {"code": e.code}


async def worker():
    while True:
        try:
            await asyncio.to_thread(tick)
        except Exception:
            logging.error("Simulator tick failed")
        await asyncio.sleep(5 if PROD else 1)
