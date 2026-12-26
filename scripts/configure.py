"""Generate a private local configuration without replacing existing settings."""

from pathlib import Path
import secrets

root = Path(__file__).resolve().parents[1]
password = secrets.token_urlsafe(32)
template = (root / ".env.example").read_text()
with (root / ".env").open("x") as out:
    out.write(
        template.replace("CHANGE_ME", password).replace(
            "POSTGRES_PASSWORD=", "POSTGRES_PASSWORD=" + password
        )
    )
print("Local configuration created. Keep it private.")
