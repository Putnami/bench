#!/usr/bin/env python3
"""Write the body of POST /tasks/check (check-1000.json) and the answer every subject must give
(check-1000.expected.json), as api/SPEC.md defines them: 1,000 items, 100 of them invalid.

The output is deterministic: the same script writes the same bytes. Run it from any directory:
    python3 api/fixtures/generate-check.py
"""
import json
import random
from pathlib import Path

ITEMS = 1000
SEED = 20261201
HERE = Path(__file__).resolve().parent

WORDS = (
    "water the plants", "write the report", "call the bank", "fix the bike", "book the train",
    "review the pull request", "pay the invoice", "clean the kitchen", "plan the trip",
    "renew the passport", "café order for Zoë", "prepare the slides", "update the résumé",
    "read chapter seven", "send the parcel", "check the backups",
)
WHEN = ("today", "tomorrow", "this week", "next week", "before Friday", "after lunch")

# Each invalid item breaks exactly one field, so every subject reports the same field.
# The title rule counts characters (code points); no title uses a character outside the
# Basic Multilingual Plane, so UTF-16 units and code points give the same length.
INVALID = (
    [("title", {"title": ""})] * 30                       # empty title
    + [("title", {"title": "x" * 201})] * 10              # one character too long
    + [("title", {"title": "y" * 240})] * 10              # far too long
    + [("title", {"done": False})] * 10                   # title missing
    + [("title", {"title": 42})] * 10                     # title not a string
    + [("done", {"title": "valid title", "done": "yes"})] * 20  # done not a boolean
    + [("done", {"title": "valid title", "done": 1})] * 10
)


def main() -> None:
    rng = random.Random(SEED)
    invalid_at = sorted(rng.sample(range(ITEMS), len(INVALID)))
    kinds = list(INVALID)
    rng.shuffle(kinds)
    bad = dict(zip(invalid_at, kinds))

    items, rejected = [], []
    for i in range(ITEMS):
        if i in bad:
            field, item = bad[i]
            items.append(item)
            rejected.append({"index": i, "field": field})
            continue
        item = {"title": f"Task {i:04d}: {rng.choice(WORDS)}, {rng.choice(WHEN)}"}
        roll = rng.random()
        if roll < 0.4:
            item["done"] = False
        elif roll < 0.7:
            item["done"] = True
        items.append(item)  # 30 % of the valid items leave done out

    body = json.dumps({"items": items}, ensure_ascii=False, separators=(",", ":"))
    (HERE / "check-1000.json").write_text(body + "\n", encoding="utf-8")
    expected = {"accepted": ITEMS - len(rejected), "rejected": rejected}
    (HERE / "check-1000.expected.json").write_text(json.dumps(expected, separators=(",", ":")) + "\n")
    print(f"check-1000.json: {len(body.encode())} bytes, {len(rejected)} invalid items")


if __name__ == "__main__":
    main()
