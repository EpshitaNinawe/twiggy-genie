"""Stream only complete, verifiable comparison sentences from Gemini."""

import asyncio
import os


def facts(options):
    result = []
    for field, label, unit in [
        ("price", "Lowest price", "INR"),
        ("eta", "Shortest ETA", "minutes"),
        ("restaurant_rating", "Highest restaurant rating", "stars"),
    ]:
        best = (max if field == "restaurant_rating" else min)(x[field] for x in options)
        winners = ", ".join(str(i + 1) for i, x in enumerate(options) if x[field] == best)
        result.append(f"{label} for option {winners} at {best} {unit}.")
    return result


async def compare(options, send, metrics):
    allowed = facts(options)
    seen = set()

    def publish(line):
        line = line.strip()
        if line in allowed and line not in seen:
            seen.add(line)
            send("text", text=line + " ")

    if metrics.get("provider") == "gemini":
        from google import genai
        from google.genai import types

        metrics["requests"] = metrics.get("requests", 0) + 1
        try:
            async with asyncio.timeout(12):
                async with genai.Client(
                    api_key=os.environ["GEMINI_API_KEY"],
                    http_options=types.HttpOptions(
                        timeout=10000, retry_options=types.HttpRetryOptions(attempts=1)
                    ),
                ).aio as client:
                    response = await client.models.generate_content_stream(
                        model=os.environ["GEMINI_MODEL"],
                        config=types.GenerateContentConfig(temperature=0.2),
                        contents="Rank these facts for a food buyer. Prioritize facts distinguishing a single option. Output exactly these three sentences, one per line, verbatim in ranked order, no formatting.\n"
                        + "\n".join(allowed),
                    )
                    buffer = ""
                    usage = None
                    async for chunk in response:
                        usage = chunk.usage_metadata or usage
                        buffer += chunk.text or ""
                        while "\n" in buffer:
                            line, buffer = buffer.split("\n", 1)
                            publish(line)
                    publish(buffer)
                    metrics["streamed_facts"] = len(seen)
                    if usage:
                        metrics["tokens"] = (metrics.get("tokens") or 0) + usage.total_token_count
                        if metrics.get("cost") is not None:
                            metrics["cost"] += (
                                usage.prompt_token_count
                                * float(os.environ["INPUT_USD_PER_MILLION"])
                                + (usage.total_token_count - usage.prompt_token_count)
                                * float(os.environ["OUTPUT_USD_PER_MILLION"])
                            ) / 1e6
                    else:
                        metrics["cost"] = None
        except Exception:
            metrics["comparison_fallback"] = True
            metrics["cost"] = None
    for line in allowed:
        publish(line)
