"""Compute fixed rates from a campaign's runtime passes: for each page, half the slowest subject's peak_rps
on that page, from the valid runtime passes (pinned) under $OUT/raw. The rates of web/SPEC.md ("Scenarios")
are web/harness/rates.json: this script gives the values to set there when the spec changes its rates.

usage: rates.py <out-dir>   Writes <out-dir>/rates-computed.json, {"<part>:<path>": requests per second}.
The slowest subject: the lowest median, over its rounds, of the cells (subject and profile).
"""
import glob
import json
import statistics
import sys

OUT = sys.argv[1]
PATHS = {"health": "/health", "home": "/", "table-100": "/table/100", "table-1000": "/table/1000",
         "nested": "/nested/a/b/c", "stream": "/stream", "static": "/static", "isr": "/isr", "tagged": "/tagged",
         "user-cached": "/user/cached", "user-live": "/user/live"}
cells = {}
for path in glob.glob(f"{OUT}/raw/*/*/runtime/r*/*.json"):
    _, subject, profile, _, _, name = path[len(OUT) + 1:].split("/")
    part, _, page = name[:-5].partition("-")
    r = json.load(open(path))
    if r.get("valid") and page in PATHS:
        cells.setdefault(f"{part}:{PATHS[page]}", {}).setdefault(f"{subject}/{profile}", []).append(r["peak_rps"])
rates, slowest = {}, {}
for item, by_cell in sorted(cells.items()):
    cell, peak = min(((c, statistics.median(v)) for c, v in by_cell.items()), key=lambda x: x[1])
    rates[item] = max(1, round(peak / 2))
    slowest[item] = {"cell": cell, "peak_rps": round(peak, 1)}
json.dump(rates, open(f"{OUT}/rates-computed.json", "w"), indent=1)
json.dump(slowest, open(f"{OUT}/rates-from.json", "w"), indent=1)
print(f"rates: {len(rates)} pages -> {OUT}/rates-computed.json", file=sys.stderr)
