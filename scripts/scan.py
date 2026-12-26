"""Conservative pre-publication check. Report paths only."""

import os, re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
skip = {
    ".git",
    ".venv",
    ".local",
    ".pytest_cache",
    ".ruff_cache",
    "__pycache__",
    "node_modules",
    "dist",
    "test-results",
    "playwright-report",
    "learning-notes",
    ".vscode",
}
pattern = re.compile(
    r'AIza[\w-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[a-zA-Z0-9]{25,}|(?i:GEMINI_API_KEY|AUTH_SECRET)\s*=\s*["\']?[a-zA-Z0-9_-]{18,}'
)
bad = []
for path, dirs, files in os.walk(root):
    dirs[:] = [d for d in dirs if d not in skip and d != "raw"]
    for f in files:
        if f.startswith(".env") and f != ".env.example":
            continue
        p = Path(path) / f
        if p.suffix in {".png", ".woff2"}:
            continue
        if pattern.search(
            p.read_text(encoding="utf8", errors="ignore")
        ) or p.suffix in {".pem", ".key", ".dump"}:
            bad.append(p.relative_to(root))
if bad:
    raise SystemExit("Check private material in " + str(bad))
print(
    "No matching key patterns in candidate source files. Review staged diff separately."
)
