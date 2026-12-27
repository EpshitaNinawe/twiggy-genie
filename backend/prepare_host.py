"""First install on a dedicated, empty Neon project. Run privately from backend."""

import os
from pathlib import Path

from alembic import command
from alembic.config import Config
from dotenv import dotenv_values
from sqlalchemy import create_engine, inspect
from sqlalchemy.engine import make_url


def direct_url(raw):
    url = make_url(raw)
    if (
        url.drivername not in ("postgresql", "postgresql+psycopg")
        or not url.host
        or not url.host.endswith(".neon.tech")
        or "-pooler" in url.host
        or not url.password
        or not url.database
        or url.port not in (5432, None)
        or set(url.query) - {"sslmode", "channel_binding"}
        or url.query.get("sslmode") not in ("require", "verify-full")
    ):
        raise ValueError("Expected a direct Neon project connection with TLS")
    return url.set(drivername="postgresql+psycopg").update_query_dict(
        {"sslmode": "verify-full", "sslrootcert": "system"}
    )


def prepare():
    raw = dotenv_values(Path(__file__).resolve().parents[1] / ".env.deploy", interpolate=False).get(
        "NEON_DATABASE_URL"
    )
    if not raw:
        raise SystemExit("Set NEON_DATABASE_URL in the ignored .env.deploy first.")
    url = direct_url(raw)
    with create_engine(url, hide_parameters=True).connect() as conn:
        if inspect(conn).get_table_names():
            raise SystemExit("Database already contains tables. First install stopped.")
    os.environ.update(
        DATABASE_URL=url.render_as_string(hide_password=False),
        ENVIRONMENT="development",
        GEMINI_API_KEY="",
    )
    from app.seed import seed

    config = Config("alembic.ini")
    command.upgrade(config, "head")
    seed()
    seed()
    command.check(config)
    print("Migrations and two private seed checks passed.")


if __name__ == "__main__":
    try:
        prepare()
    except Exception as error:
        raise SystemExit(
            f"Hosted preparation stopped ({type(error).__name__}). Check the connection and migration state privately."
        ) from None
