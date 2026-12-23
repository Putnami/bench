#!/usr/bin/env bash
# A/A test of the machine (METHOD.md, section 3): the anchor `bun`, profile default, route `get`, N passes,
# each on a fresh container, labelled A and B in turn. The gap between the median CPU time per request of the
# A passes and of the B passes, |median(A) - median(B)| / median, must be at most 3 %. The spread,
# (max - min) / median, is reported with it.
# usage: aa.sh [<passes>]   Writes $OUT/aa.csv, $OUT/aa.json and $OUT/raw-aa/p<n>/.
source "$(dirname "$0")/lib.sh"
passes=${1:-10}
for n in $(seq "$passes"); do
  ROUTES=get "$HARNESS/runtime.sh" bun default pinned "$n" "$OUT/raw-aa/p$n" || log "A/A pass $n failed"
done
python3 - "$OUT" "$passes" <<'PY'
import json, statistics, sys
out, passes = sys.argv[1], int(sys.argv[2])
bound = 0.03
rows, values = ["pass,label,cpu_per_request_us,peak_rps,valid,invalid"], {"A": [], "B": []}
for n in range(1, passes + 1):
    label = "AB"[(n - 1) % 2]
    try:
        r = json.load(open(f"{out}/raw-aa/p{n}/get.json"))
    except FileNotFoundError:
        rows.append(f"{n},{label},,,false,no result")
        continue
    cpu = r.get("cpu_per_request_us")
    rows.append(f"{n},{label},{cpu or ''},{r.get('peak_rps') or ''},{str(r['valid']).lower()},\"{'; '.join(r['invalid'])}\"")
    if r["valid"] and cpu:
        values[label].append(cpu)
every = values["A"] + values["B"]
median = statistics.median(every) if every else None
median_a = statistics.median(values["A"]) if values["A"] else None
median_b = statistics.median(values["B"]) if values["B"] else None
gap = abs(median_a - median_b) / median if median_a and median_b else None
spread = (max(every) - min(every)) / median if len(every) > 1 else None
passed = gap is not None and gap <= bound
open(f"{out}/aa.csv", "w").write("\n".join(rows) + "\n")
json.dump({"subject": "bun", "route": "get", "passes": passes, "valid_passes": len(every), "median_us": median,
           "median_a_us": median_a, "median_b_us": median_b, "gap": gap, "bound": bound, "passed": passed,
           "spread": spread}, open(f"{out}/aa.json", "w"), indent=1)
if gap is None:
    print(f"A/A: {len(every)} valid passes of {passes}, too few to compare A and B: FAILED", file=sys.stderr)
else:
    print(f"A/A: {len(every)} valid passes of {passes}, gap between A and B {gap:.2%} (at most {bound:.0%}): "
          f"{'passed' if passed else 'FAILED'}, spread {spread:.2%}", file=sys.stderr)
PY
