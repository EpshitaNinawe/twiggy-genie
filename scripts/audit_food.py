"""Run from the repository root with the private dataset in place."""

import json, sys
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "backend"))
from app.food import base, tags_for

rows = json.loads((root / "data/raw/dishes.json").read_text(encoding="utf8"))
assets = root / "frontend/public"
manifest = {}
counts = Counter()
for d in rows:
    name = base(d["name"])
    tags = tags_for(name)
    assert tags, name
    file = "/dishes/" + name.replace(" ", "-") + ".webp"
    assert (assets / file[1:]).read_bytes()[8:12] == b"WEBP"
    item = manifest.setdefault(
        name, dict(category=tags[0], asset=file, diet=d["veg_type"], originals=[])
    )
    assert item["diet"] == d["veg_type"]
    if d["name"] not in item["originals"]:
        item["originals"].append(d["name"])
    counts.update(tags)
assert len(rows) == 3000 and len(manifest) == 46
for item in manifest.values():
    item["originals"].sort()
out = dict(
    source="OpenAI ImageGen, original project illustrations",
    license="Generated for Twiggy Genie, no stock license or exclusivity claimed",
    mapping="Exact base name with diet check",
    review="Visually checked at base dish level, serving and garnish illustrative",
    fallback="/genie.svg",
    dishes=manifest,
)
(root / "frontend/src/illustrations.json").write_text(
    json.dumps(out, indent=2, sort_keys=True) + "\n"
)
print(counts, len(manifest), sum(len(m["originals"]) for m in manifest.values()))
