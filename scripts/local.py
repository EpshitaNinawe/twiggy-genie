"""One-time private Windows development cluster setup."""

import secrets, subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
local = root / ".local"
local.mkdir(exist_ok=True)
config = root / ".env"
if not config.exists():
    password = secrets.token_urlsafe(32)
    config.write_text(
        (root / ".env.example")
        .read_text()
        .replace("CHANGE_ME", password)
        .replace("POSTGRES_PASSWORD=", "POSTGRES_PASSWORD=" + password)
    )
bin_dir = next(local.rglob("initdb.exe")).parent
data = local / "cluster"
if not data.exists():
    secret = local / "password.tmp"
    secret.write_text(
        next(
            x.split("=", 1)[1]
            for x in config.read_text().splitlines()
            if x.startswith("POSTGRES_PASSWORD=")
        )
    )
    try:
        subprocess.run(
            [
                bin_dir / "initdb.exe",
                "-D",
                data,
                "-U",
                "twiggy",
                "--encoding=UTF8",
                "--locale=C",
                "-A",
                "scram-sha-256",
                "--pwfile",
                secret,
            ],
            check=True,
        )
    finally:
        secret.unlink()
subprocess.run(
    [
        bin_dir / "pg_ctl.exe",
        "-D",
        data,
        "-l",
        local / "postgres.log",
        "-o",
        "-h 127.0.0.1 -p 55432",
        "start",
    ],
    check=True,
)
