"""Serve a temporary loopback-only instance. Skip Gemini unless explicitly requested."""

import os, sys, threading, time, subprocess
from pathlib import Path
import uvicorn
from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
import secrets

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "backend"))
os.environ.update(MCP_SERVER_URL="http://127.0.0.1:8129/mcp", WEATHER_ENABLED="false")
browser = "--browser" in sys.argv
if browser:
    if (
        "--dinner" not in sys.argv
        or "--live" in sys.argv
        or not (root / "frontend/dist/index.html").exists()
    ):
        raise SystemExit("Build frontend first, then use --dinner --browser without --live")
    os.environ.update(TEST_SITE="http://127.0.0.1:8129", FRONTEND_URL="http://127.0.0.1:8129")
    sys.argv.remove("--browser")
if "--live" not in sys.argv:
    os.environ["GEMINI_API_KEY"] = ""
load_dotenv(root / ".env")
if "--live" in sys.argv:
    os.environ["INPUT_USD_PER_MILLION"] = os.getenv("INPUT_USD_PER_MILLION") or "0.25"
    os.environ["OUTPUT_USD_PER_MILLION"] = os.getenv("OUTPUT_USD_PER_MILLION") or "1.50"
if "--dinner" in sys.argv:
    # This clock override only exists in this private evaluation process.
    url = make_url(os.getenv("TEST_DATABASE_URL") or os.environ["DATABASE_URL"])
    if url.host not in ("127.0.0.1", "localhost") or os.getenv("ENVIRONMENT") == "production":
        raise SystemExit("Dinner harness requires a local test cluster")
    db = url.set(database="twiggy_test")
    schema = "dinner_" + secrets.token_hex(8)
    with create_engine(db).begin() as conn:
        conn.execute(text("CREATE SCHEMA " + schema))
    os.environ["DATABASE_URL"] = db.update_query_dict(
        {"options": "-csearch_path=" + schema}
    ).render_as_string(hide_password=False)
    from app import catalog
    from app.db import Base, engine
    from app.seed import seed

    if browser:
        from alembic.config import Config
        from alembic import command

        config = Config(str(root / "backend/alembic.ini"))
        command.upgrade(config, "head")
        seed()
        command.check(config)
    else:
        Base.metadata.create_all(engine)
    seed()

    class Dinner(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.now(tz).replace(hour=19, minute=0, second=0)

    catalog.datetime = Dinner
    os.environ["EVAL_CLOCK"] = "19:00 IST (test schema)"
    sys.argv.remove("--dinner")
server = uvicorn.Server(
    uvicorn.Config("app.main:app", host="127.0.0.1", port=8129, access_log=False, log_level="error")
)
thread = threading.Thread(target=server.run, daemon=True)
thread.start()
while thread.is_alive() and not server.started:
    time.sleep(0.1)
if not server.started:
    raise SystemExit("Startup failed")
try:
    if browser:
        env = {
            k: v
            for k, v in os.environ.items()
            if k not in ("DATABASE_URL", "TEST_DATABASE_URL", "POSTGRES_PASSWORD", "GEMINI_API_KEY")
        }
        subprocess.run(
            [
                "npm.cmd" if os.name == "nt" else "npm",
                "run",
                "e2e",
                "--",
                "--reporter=line",
                *sys.argv[1:],
            ],
            cwd=root / "frontend",
            env=env,
            check=True,
        )
    else:
        subprocess.run(
            [
                sys.executable,
                str(root / ("evals/language.py" if "--language" in sys.argv else "evals/run.py")),
                "--url",
                "http://127.0.0.1:8129",
                *sys.argv[1:],
            ],
            check=True,
        )
finally:
    server.should_exit = True
    thread.join(6)
    if os.getenv("EVAL_CLOCK") and "schema" in globals():
        with engine.begin() as conn:
            conn.execute(text("DROP SCHEMA " + schema + " CASCADE"))
