"""Compute fixed rates from a campaign's runtime passes (api/SPEC.md, "Scenarios"): for each route, half the
slowest cell's peak_rps on that route, from the valid runtime passes (pinned) under $OUT/raw. The slowest cell
(subject and profile): the lowest median over its rounds. A campaign on several VMs runs at the same rates on
every VM, so the rates are set once, here, and committed in api/harness/rates.json before the campaign.

usage: rates.py <out-dir>   Writes <out-dir>/rates-computed.json, {"<route>": requests per second}, and
<out-dir>/rates-from.json, the cell each rate comes from.
"""
import glob
import json
import statistics
import sys

OUT = sys.argv[1]
cells = {}
for path in glob.glob(f"{OUT}/raw/*/*/runtime/r*/*.json"):
    _, subject, profile, _, _, name = path[len(OUT) + 1:].split("/")
    r = json.load(open(path))
    if r.get("valid") and r.get("peak_rps"):
        cells.setdefault(name[:-5], {}).setdefault(f"{subject}/{profile}", []).append(r["peak_rps"])
rates, slowest = {}, {}
for route, by_cell in sorted(cells.items()):
    cell, peak = min(((c, statistics.median(v)) for c, v in by_cell.items()), key=lambda x: x[1])
    rates[route] = max(1, round(peak / 2))
    slowest[route] = {"cell": cell, "peak_rps": round(peak, 1)}
json.dump(rates, open(f"{OUT}/rates-computed.json", "w"), indent=1)
json.dump(slowest, open(f"{OUT}/rates-from.json", "w"), indent=1)
print(f"rates: {len(rates)} routes -> {OUT}/rates-computed.json", file=sys.stderr)
