"""Collect a campaign's raw output into results.csv (long format of results/README.md), invalid.csv,
load/passes.csv, manifest.json and summary.md.

usage: results.py <out-dir>
Only valid passes give result rows. Each KPI also gets median, min and max rows over its rounds.
"""
import csv
import datetime
import glob
import json
import os
import statistics
import subprocess
import sys

OUT = sys.argv[1]
CAMPAIGN = os.environ.get("CAMPAIGN", os.path.basename(os.path.abspath(OUT)))
MAIN_VERSION = {"bun": "bun", "elysia": "elysia", "putnami-ts": "@putnami/application", "hono": "hono",
                "nestjs": "@nestjs/core", "express": "express", "fastify": "fastify"}
# The pairs of api/SPEC.md ("Pairs"): (name, anchor of the ratios, [(subject, profile)...]).
PAIRS = (("floor, Bun and Node.js", "bun", [("putnami-ts", "bare"), ("putnami-ts", "minimal"), ("bun", "default"),
                                            ("elysia", "default"), ("hono", "default"), ("nestjs", "minimal"),
                                            ("express", "minimal"), ("fastify", "minimal")]),)
# The ladder of api/SPEC.md ("Ladder"): putnami-ts's rungs, in order. Each delta is quoted against the rung below,
# and as a share of the `get` request of the first rung.
LADDER = ("bare", "minimal", "secure", "logged", "default", "observed")
RUNTIME_KPIS = (("cpu_per_request", "cpu_per_request_us", "µs"), ("peak_rps", "peak_rps", "requests/s"),
                ("memory_under_load", "memory_under_load_mib", "MiB"))
STARTUP_KPIS = (("start_to_ready", "start_to_ready_ms", "ms"), ("start_to_first_query", "start_to_first_query_ms", "ms"),
                ("first_request", "first_request_ms", "ms"), ("memory_idle", "memory_idle_mib", "MiB"))
ROUTES = ("health", "get", "list", "post", "check")


def load(path):
    with open(path) as f:
        return json.load(f)


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.strip()


images = {os.path.basename(p)[:-5]: load(p) for p in glob.glob(f"{OUT}/images/*.json")}


def version(subject):
    return images.get(subject, {}).get("versions", {}).get(MAIN_VERSION.get(subject, ""), "")


def measured_at(path):
    return datetime.datetime.fromtimestamp(os.path.getmtime(path), datetime.timezone.utc).date().isoformat()


rows, invalid, load_rows = [], [], []


def row(subject, profile, scenario, condition, item, kpi, rnd, value, unit, date, subject_version=None):
    rows.append({"campaign": CAMPAIGN, "category": "api", "subject": subject,
                 "subject_version": version(subject) if subject_version is None else subject_version,
                 "profile": profile, "scenario": scenario, "condition": condition, "item": item, "kpi": kpi,
                 "round": rnd, "value": value, "unit": unit, "measured_at": date})


for path in sorted(glob.glob(f"{OUT}/raw/*/*/runtime*/r*/*.json")):
    parts = path[len(OUT) + 1:].split("/")
    _, subject, profile, scenario, rdir, name = parts
    route, rnd = name[:-5], rdir[1:]
    if route not in ROUTES:
        continue
    condition = "quota" if scenario == "runtime-quota" else "pinned"
    r = load(path)
    load_rows.append({"subject": subject, "profile": profile, "scenario": scenario, "round": rnd, "item": route,
                      "valid": r.get("valid"), "loadavg_before_1m": (r.get("loadavg_before") or [None])[0],
                      "loadavg_after_1m": (r.get("loadavg_after") or [None])[0],
                      "generator_share": r.get("generator_share"), "postgres_cores": r.get("postgres_cores"),
                      "service_cpu_usec": r.get("service_cpu_usec"), "window_s": (r.get("window_us") or 0) / 1e6,
                      "steal_max": r.get("steal_max"),
                      "busy_cores": " ".join(f"{c[3:]}:{v['busy']:.0%}" for c, v in (r.get("cores") or {}).items()
                                             if v["busy"] >= 0.05)})
    if not r.get("valid"):
        invalid.append({"subject": subject, "profile": profile, "scenario": scenario, "round": rnd, "item": route,
                        "cause": "; ".join(r.get("invalid", []))})
        continue
    for kpi, key, unit in RUNTIME_KPIS:
        if r.get(key) is not None:
            row(subject, profile, scenario, condition, route, kpi, rnd, round(r[key], 2), unit, measured_at(path))

# Fixed rate: latency at the rate of rates.json, oha with latency correction (rate.py).
for path in sorted(glob.glob(f"{OUT}/raw/*/*/fixed-rate/r*/*.json")):
    _, subject, profile, _, rdir, name = path[len(OUT) + 1:].split("/")
    route, rnd = name[:-5], rdir[1:]
    if route not in ROUTES:
        continue
    r = load(path)
    if not r.get("valid"):
        invalid.append({"subject": subject, "profile": profile, "scenario": "fixed-rate", "round": rnd, "item": route,
                        "cause": "; ".join(r.get("invalid", []))})
        continue
    for kpi in ("latency_p50", "latency_p99"):
        if r.get(f"{kpi}_ms") is not None:
            row(subject, profile, "fixed-rate", "pinned", route, kpi, rnd, round(r[f"{kpi}_ms"], 3), "ms", measured_at(path))

for path in sorted(glob.glob(f"{OUT}/raw/*/*/startup/r*/starts.jsonl")):
    _, subject, profile, _, rdir, _ = path[len(OUT) + 1:].split("/")
    starts = [json.loads(line) for line in open(path) if line.strip()]
    bad = [s for s in starts if "error" in s or "start_to_first_query_ms" not in s]
    for s in bad:
        invalid.append({"subject": subject, "profile": profile, "scenario": "startup", "round": rdir[1:],
                        "item": f"start {s.get('start')}", "cause": s.get("error", "no first query")})
    good = [s for s in starts if s not in bad]
    for kpi, key, unit in STARTUP_KPIS:
        values = [s[key] for s in good if s.get(key) is not None]
        if values:
            row(subject, profile, "startup", "", "/health" if kpi == "start_to_ready" else "/tasks?limit=20",
                kpi, rdir[1:], round(statistics.median(values), 2), unit, measured_at(path))

for path in sorted(glob.glob(f"{OUT}/raw/*/*/features/r1/features.json")):
    _, subject, profile, *_ = path[len(OUT) + 1:].split("/")
    for kpi, value in load(path)["features"].items():
        row(subject, profile, "features", "", kpi, kpi, "1", value, "", measured_at(path))

for subject, img in images.items():
    row(subject, "default", "startup", "", "image", "image_size", "1", round(img["size_bytes"] / 2**20, 1), "MiB",
        measured_at(f"{OUT}/images/{subject}.json"))

# Summary rows: median, min and max over the rounds of each numeric KPI.
groups = {}
for r in rows:
    if isinstance(r["value"], (int, float)) and r["kpi"] != "image_size":
        groups.setdefault(tuple(r[k] for k in ("subject", "profile", "scenario", "condition", "item", "kpi", "unit")), []).append(r)
for key, members in groups.items():
    subject, profile, scenario, condition, item, kpi, unit = key
    values, date, ver = [m["value"] for m in members], max(m["measured_at"] for m in members), members[0]["subject_version"]
    for name, value in (("median", statistics.median(values)), ("min", min(values)), ("max", max(values))):
        row(subject, profile, scenario, condition, item, kpi, name, round(value, 2), unit, date, ver)

fields = ["campaign", "category", "subject", "subject_version", "profile", "scenario", "condition", "item", "kpi",
          "round", "value", "unit", "measured_at"]
with open(f"{OUT}/results.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fields)
    w.writeheader()
    w.writerows(rows)
with open(f"{OUT}/invalid.csv", "w", newline="") as f:
    w = csv.DictWriter(f, ["subject", "profile", "scenario", "round", "item", "cause"])
    w.writeheader()
    w.writerows(invalid)
os.makedirs(f"{OUT}/load", exist_ok=True)
if load_rows:
    with open(f"{OUT}/load/passes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(load_rows[0]))
        w.writeheader()
        w.writerows(load_rows)

# Manifest.
machine = load(f"{OUT}/machine.json") if os.path.exists(f"{OUT}/machine.json") else {}
aa = load(f"{OUT}/aa.json") if os.path.exists(f"{OUT}/aa.json") else None
vms = load(f"{OUT}/vms.json") if os.path.exists(f"{OUT}/vms.json") else None
manifest = {
    # date and bench: the campaign's last day of measure and its category, for tools that read many campaigns.
    "date": max((r["measured_at"] for r in rows), default=None), "bench": "api",
    "campaign": CAMPAIGN, "category": "api", "spec_version": 1, "harness_commit": machine.get("harness_commit"),
    "machine": {"provider": "gcp" if machine.get("zone") else None, "type": machine.get("machine_type"),
                "threads_per_core": 1 if machine.get("zone") else None, "turbo_mode": "ALL_CORE_MAX" if machine.get("zone") else None,
                "zone": machine.get("zone"), "cpu_model": machine.get("cpu_model"), "kernel": machine.get("kernel"),
                "cmdline": machine.get("cmdline"), "docker": machine.get("docker"),
                "postgres": sh(f"docker image inspect {machine.get('postgres_image', 'postgres:17')} --format '{{{{index .RepoDigests 0}}}}'"),
                "load_generators": {"wrk": sh("docker run --rm api-tools sh -c 'wrk -v 2>&1 | head -1'"),
                                    "oha": sh("docker run --rm api-tools oha --version")}},
    "anchors": ["bun", "putnami-ts"],
    "aa": aa,
    "vms": vms,
    "rates": load(f"{OUT}/rates.json") if os.path.exists(f"{OUT}/rates.json") else None,
    "subjects": {s: {"versions": i["versions"], "image": i["image"], "image_size_bytes": i["size_bytes"],
                     **({"images": i["images"]} if i.get("images") else {})} for s, i in images.items()},
    "harness": {"cores": machine.get("cores"), "load": machine.get("load")},
    "agent": None,
}
with open(f"{OUT}/manifest.json", "w") as f:
    json.dump(manifest, f, indent=1)

# Human summary.
def med(subject, profile, scenario, item, kpi):
    vals = {r["round"]: r["value"] for r in rows if (r["subject"], r["profile"], r["scenario"], r["item"], r["kpi"]) ==
            (subject, profile, scenario, item, kpi) and r["round"] in ("median", "min", "max")}
    if not vals:
        return "-"
    fmt = "{:.0f}" if kpi == "peak_rps" else "{:.2f}" if kpi in ("latency_p50", "latency_p99") else "{:.1f}"
    return f"{fmt.format(vals['median'])} ({fmt.format(vals['min'])}-{fmt.format(vals['max'])})"


cells = sorted({(r["subject"], r["profile"]) for r in rows})
lines = [f"# Summary of {CAMPAIGN}", ""]
aa_line = lambda a: (f"{a['valid_passes']} valid passes of {a['passes']}, gap between A and B "
                     + (f"{a['gap']:.2%}" if a.get("gap") is not None else "n/a") + f" (at most {a.get('bound', 0.03):.0%}): "
                     + ("passed" if a.get("passed") else "FAILED") + ", spread "
                     + (f"{a['spread']:.2%}" if a.get("spread") is not None else "n/a")
                     + (f", median {a['median_us']:.1f} µs" if a.get("median_us") else ""))
if aa:
    lines += [f"A/A: {aa_line(aa)}", ""]
if vms:
    lines += [f"{len(vms)} VMs, one A/A test each:", ""]
    lines += [f"- {v['vm']}: {v.get('zone')}, rounds {' '.join(v['rounds'])}, "
              + (f"A/A {aa_line(v['aa'])}" if v.get("aa") else "no A/A") for v in vms] + [""]


def median_of(subject, profile, scenario, item, kpi):
    for r in rows:
        if (r["subject"], r["profile"], r["scenario"], r["item"], r["kpi"], r["round"]) == (subject, profile, scenario, item, kpi, "median"):
            return r["value"]
    return None


# The pairs: CPU time per request (runtime, pinned), and its ratio to the pair's anchor.
for name, anchor, members in PAIRS:
    anchor_profile = next(p for s, p in members if s == anchor)
    present = [(s, p) for s, p in members if any(median_of(s, p, "runtime", r, "cpu_per_request") for r in ROUTES)]
    if not present:
        continue
    lines += [f"## pair {name}: cpu_per_request µs, median (× {anchor}/{anchor_profile})", "",
              "| subject | profile | " + " | ".join(ROUTES) + " |", "|---|---|" + "---|" * len(ROUTES)]
    for s, p in present:
        cells_ = []
        for r in ROUTES:
            v, a = median_of(s, p, "runtime", r, "cpu_per_request"), median_of(anchor, anchor_profile, "runtime", r, "cpu_per_request")
            cells_.append("-" if v is None else f"{v:.1f}" + (f" (×{v / a:.2f})" if a else ""))
        lines.append(f"| {s} | {p} | " + " | ".join(cells_) + " |")
    lines.append("")
# The ladder: each rung's CPU time per request, its delta from the rung below, and that delta as a share of the
# `get` request of the first rung. A delta within the A/A gap, as a share of the rung below, is not resolved.
rungs = [p for p in LADDER if any(median_of("putnami-ts", p, "runtime", r, "cpu_per_request") for r in ROUTES)]
if rungs:
    gap = (aa or {}).get("gap")
    base_get = median_of("putnami-ts", rungs[0], "runtime", "get", "cpu_per_request")
    lines += [f"## ladder, putnami-ts: cpu_per_request µs, median (delta from the rung below; delta as % of "
              f"{rungs[0]}'s get, {base_get or 0:.1f} µs)", "",
              "A delta within the A/A gap (" + (f"{gap:.2%}" if gap is not None else "n/a") + ") of the rung below reads "
              "`within A/A`.", "", "| rung | profile | " + " | ".join(ROUTES) + " |", "|---|---|" + "---|" * len(ROUTES)]
    for i, p in enumerate(rungs):
        cells_ = []
        for r in ROUTES:
            v = median_of("putnami-ts", p, "runtime", r, "cpu_per_request")
            below = median_of("putnami-ts", rungs[i - 1], "runtime", r, "cpu_per_request") if i else None
            if v is None:
                cells_.append("-")
            elif below is None:
                cells_.append(f"{v:.1f}")
            elif gap is not None and abs(v - below) <= gap * below:
                cells_.append(f"{v:.1f} ({v - below:+.1f}, within A/A)")
            else:
                cells_.append(f"{v:.1f} ({v - below:+.1f}" + (f", {(v - below) / base_get:+.1%}" if base_get else "") + ")")
        lines.append(f"| {i + 1} | {p} | " + " | ".join(cells_) + " |")
    lines.append("")
for scenario in ("runtime", "runtime-quota"):
    if not any(r["scenario"] == scenario for r in rows):
        continue
    for kpi in ("cpu_per_request", "peak_rps", "memory_under_load"):
        lines += [f"## {scenario}: {kpi}, median (min-max)", "", "| subject | profile | " + " | ".join(ROUTES) + " |",
                  "|---|---|" + "---|" * len(ROUTES)]
        for s, p in cells:
            lines.append(f"| {s} | {p} | " + " | ".join(med(s, p, scenario, r, kpi) for r in ROUTES) + " |")
        lines.append("")
if any(r["scenario"] == "fixed-rate" for r in rows):
    rates = manifest["rates"] or {}
    for kpi in ("latency_p50", "latency_p99"):
        lines += [f"## fixed-rate: {kpi} ms, median (min-max)", "",
                  "| subject | profile | " + " | ".join(f"{r} ({rates.get(r, '-')}/s)" for r in ROUTES) + " |",
                  "|---|---|" + "---|" * len(ROUTES)]
        for s, p in cells:
            if any(x["scenario"] == "fixed-rate" and (x["subject"], x["profile"]) == (s, p) for x in rows):
                lines.append(f"| {s} | {p} | " + " | ".join(med(s, p, "fixed-rate", r, kpi) for r in ROUTES) + " |")
        lines.append("")
lines += ["## startup, median of the rounds' medians (min-max)", "", "| subject | profile | start_to_ready ms | start_to_first_query ms | first_request ms | memory_idle MiB |", "|---|---|---|---|---|---|"]
for s, p in cells:
    lines.append(f"| {s} | {p} | " + " | ".join(med(s, p, "startup", "/health" if k == "start_to_ready" else "/tasks?limit=20", k)
                                                 for k, _, _ in STARTUP_KPIS) + " |")
feats = ["security_headers", "origin_check", "body_limit", "request_deadline", "method_handling", "validation_errors",
         "request_id", "request_log", "telemetry"]
lines += ["", "## features", "", "| subject | profile | " + " | ".join(feats) + " |", "|---|---|" + "---|" * len(feats)]
for s, p in cells:
    vals = {r["kpi"]: r["value"] for r in rows if (r["subject"], r["profile"], r["scenario"]) == (s, p, "features")}
    if vals:
        lines.append(f"| {s} | {p} | " + " | ".join(vals.get(k, "-") for k in feats) + " |")
# Conformance (conformance.sh): every check must pass on every subject and profile; a failed check is a defect of the
# subject, listed here, not a measure.
conformance = sorted(glob.glob(f"{OUT}/raw/*/*/conformance/r1/conformance.json"))
if conformance:
    lines += ["", "## conformance", "", "| subject | profile | suites | passed | failed | failed checks |", "|---|---|---|---|---|---|"]
    for path in conformance:
        _, subject, profile, *_ = path[len(OUT) + 1:].split("/")
        c = load(path)
        failed = "; ".join(x["name"] for x in c["checks"] if not x["ok"]) or "-"
        lines.append(f"| {subject} | {profile} | {','.join(c['suites'])} | {c.get('passed', 0)} | {c.get('failed', 0)} | {failed} |")
lines += ["", f"## invalid passes: {len(invalid)}", ""] + [f"- {i['subject']}/{i['profile']} {i['scenario']} r{i['round']} {i['item']}: {i['cause']}" for i in invalid]
if os.path.exists(f"{OUT}/passes.csv"):
    passes = list(csv.DictReader(open(f"{OUT}/passes.csv")))
    by_kind = {}
    for p in passes:
        by_kind.setdefault(p["kind"], []).append(int(p["seconds"]))
    lines += ["", "## pass durations", "", "| kind | passes | median s | total s |", "|---|---|---|---|"]
    for kind, secs in by_kind.items():
        lines.append(f"| {kind} | {len(secs)} | {statistics.median(secs):.0f} | {sum(secs)} |")
    lines.append(f"\nTotal: {sum(sum(v) for v in by_kind.values()) / 60:.1f} min")
with open(f"{OUT}/summary.md", "w") as f:
    f.write("\n".join(lines) + "\n")
print(f"results: {len(rows)} rows, {len(invalid)} invalid passes; {OUT}/summary.md", file=sys.stderr)
