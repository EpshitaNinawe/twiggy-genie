"""Exercise a single synthetic native function call without logging secrets."""

import asyncio, logging
from app.db import os
from app.planner import interpret


async def verify():
    logging.disable(logging.CRITICAL)
    if not os.getenv("GEMINI_API_KEY"):
        raise SystemExit("No key configured")
    metrics = {}
    try:
        plan = await interpret("Find spicy veg food under 350", metrics)
        print(
            "Provider:",
            metrics.get("provider"),
            "tokens:",
            metrics.get("tokens"),
            "intent:",
            plan.action,
            "budget:",
            plan.budget,
        )
        if metrics.get("provider") != "gemini":
            raise SystemExit(
                "No verified Gemini response. Check model access, quota and connectivity."
            )
    except Exception as exc:
        raise SystemExit("Configuration failure: " + type(exc).__name__) from None


asyncio.run(verify())
