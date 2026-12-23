"""Collect a campaign's raw output into results.csv (long format of results/README.md), invalid.csv,
load/passes.csv, manifest.json and summary.md.

usage: results.py <out-dir>
Only valid passes give result rows. Each numeric KPI also gets median, min and max rows over its
rounds. The item is "<part>:<path>": part A is `render`, part B `cache` (web/SPEC.md).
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
PATHS = {"health": "/health", "home": "/", "table-100": "/table/100", "table-1000": "/table/1000",
         "nested": "/nested/a/b/c", "stream": "/stream", "static": "/static", "isr": "/isr", "tagged": "/tagged",
         "isr-short": "/isr/short", "isr-page": "/isr/page",
         "user-cached": "/user/cached", "user-one": "/user/cached as user 1", "user-live": "/user/live"}
CACHE_PAGES = {"home": "/", "static": "/static", "isr": "/isr", "tagged": "/tagged", "user-cached": "/user/cached",
               "user-live": "/user/live"}
# The variants of a page (web/SPEC.md, "Variants of a page"): a table of their own, never a column across subjects.
VARIANTS = {"/isr": ("/isr/short", "/isr/page")}
# id, key of the raw JSON, unit, scale, digits. fetches_per_request: part B only (measure.py counts fetchRows there).
RUNTIME_KPIS = (("cpu_per_request", "cpu_per_request_us", "µs", 1, 2), ("peak_rps", "peak_rps", "requests/s", 1, 2),
                ("memory_under_load", "memory_under_load_mib", "MiB", 1, 2),
                ("bytes_per_request", "bytes_per_request", "KiB", 1 / 1024, 2),
                ("fetches_per_request", "fetches_per_request", "fetches/request", 1, 4))
# The publication of web/SPEC.md, "Publication": who pays the rebuild and what it costs. publish_post is timed, never compared.
PUBLISH_KPIS = (("publish_rebuild_paid_by", "paid_by", "who"), ("publish_post", "post_ms_p50", "ms"),
                ("publish_first_get", "first_get_ms_p50", "ms"), ("publish_first_request_fresh", "first_request_fresh", "of 10"),
                ("publish_rebuild_cpu", "rebuild_cpu_us", "µs"), ("publish_burst_cpu", "burst_cpu_us", "µs"),
                ("publish_rebuild_equivalents", "rebuild_equivalents", "rebuild equivalents"), ("publish_burst_latency_p50", "burst_ms_p50", "ms"),
                ("publish_burst_latency_max", "burst_ms_max", "ms"), ("publish_burst_fresh", "burst_fresh_p50", "of 64"))
# The representative pages of web/SPEC.md, "Scenarios": every profile runs them.
SAMPLE = {"render": ["render:/", "render:/table/1000"], "cache": ["cache:/static", "cache:/user/live"]}
# The page classes of web/SPEC.md, "Page classes", for the pages of part C.
PAGE_CLASS = {"render:/": "per request", "render:/table/100": "per request", "cache:/": "document",
              "cache:/static": "interactive", "cache:/user/cached": "interactive"}
STARTUP_KPIS = (("start_to_ready", "start_to_ready_ms", "ms"), ("start_to_first_query", "start_to_first_query_ms", "ms"),
                ("first_request", "first_request_ms", "ms"), ("memory_idle", "memory_idle_mib", "MiB"))


def load(path):
    with open(path) as f:
        return json.load(f)


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.strip()


images = {os.path.basename(p)[:-5]: load(p) for p in glob.glob(f"{OUT}/images/*.json")}


def version(subject):
    for name, img in sorted(images.items()):
        if img["subject"] == subject:
            return next((v for k, v in img["versions"].items() if k not in ("runtime", "putnami")), "")
    return ""


def measured_at(path):
    return datetime.datetime.fromtimestamp(os.path.getmtime(path), datetime.timezone.utc).date().isoformat()


def split(path):
    """raw/<subject>/<profile>/<scenario>/r<round>/<file> -> subject, profile, scenario, round, file"""
    _, subject, profile, scenario, rdir, name = path[len(OUT) + 1:].split("/")
    return subject, profile, scenario, rdir[1:], name


def item_of(name):
    part, _, page = name.rsplit(".", 1)[0].partition("-")
    return part, f"{part}:{PATHS.get(page, page)}"


rows, invalid, load_rows = [], [], []


def row(subject, profile, scenario, condition, item, kpi, rnd, value, unit, date):
    rows.append({"campaign": CAMPAIGN, "category": "web", "subject": subject, "subject_version": version(subject),
                 "profile": profile, "scenario": scenario, "condition": condition, "item": item, "kpi": kpi,
                 "round": rnd, "value": value, "unit": unit, "measured_at": date})


def bad(subject, profile, scenario, rnd, item, cause):
    invalid.append({"subject": subject, "profile": profile, "scenario": scenario, "round": rnd, "item": item, "cause": cause})


for path in sorted(glob.glob(f"{OUT}/raw/*/*/runtime*/r*/*.json")):
    subject, profile, scenario, rnd, name = split(path)
    _, item = item_of(name)
    condition = "quota" if scenario == "runtime-quota" else "pinned"
    r = load(path)
    load_rows.append({"subject": subject, "profile": profile, "scenario": scenario, "round": rnd, "item": item,
                      "valid": r.get("valid"), "loadavg_before_1m": (r.get("loadavg_before") or [None])[0],
                      "loadavg_after_1m": (r.get("loadavg_after") or [None])[0], "generator_share": r.get("generator_share"),
                      "service_cpu_usec": r.get("service_cpu_usec"), "window_s": (r.get("window_us") or 0) / 1e6,
                      "steal_max": r.get("steal_max"), "memory_method": r.get("memory_method"),
                      "prime_s": (r.get("prime") or {}).get("seconds"), "prime_to_window_end_s": r.get("prime_to_window_end_s"),
                      "fetches": r.get("fetches"), "fetches_unavailable": r.get("fetches_unavailable"),
                      "busy_cores": " ".join(f"{c[3:]}:{v['busy']:.0%}" for c, v in (r.get("cores") or {}).items() if v["busy"] >= 0.05)})
    if not r.get("valid"):
        bad(subject, profile, scenario, rnd, item, "; ".join(r.get("invalid", [])))
        continue
    for kpi, key, unit, scale, digits in RUNTIME_KPIS:
        if r.get(key) is not None:
            row(subject, profile, scenario, condition, item, kpi, rnd, round(r[key] * scale, digits), unit, measured_at(path))

for path in sorted(glob.glob(f"{OUT}/raw/*/*/fixed-rate/r*/*.json")):
    subject, profile, scenario, rnd, name = split(path)
    _, item = item_of(name)
    r = load(path)
    if not r.get("valid"):
        bad(subject, profile, scenario, rnd, item, "; ".join(r.get("invalid", [])))
        continue
    for kpi in ("latency_p50", "latency_p99"):
        row(subject, profile, scenario, "", item, kpi, rnd, round(r[kpi + "_ms"], 3), "ms", measured_at(path))

for path in sorted(glob.glob(f"{OUT}/raw/*/*/timing/r*/*.json")):
    subject, profile, scenario, rnd, name = split(path)
    _, item = item_of(name)
    r = load(path)
    if not r.get("valid"):
        bad(subject, profile, scenario, rnd, item, "; ".join(r.get("invalid", [])))
        continue
    for kpi in ("ttfb", "first_content", "last_byte"):
        row(subject, profile, scenario, "", item, kpi, rnd, round(r[kpi + "_ms"], 3), "ms", measured_at(path))

for path in sorted(glob.glob(f"{OUT}/raw/*/*/browser/r*/*.json")):
    subject, profile, scenario, rnd, name = split(path)
    part = name[:-5]
    for page, r in load(path).items():
        if page == "browser":
            continue
        item = f"{part}:{page}"
        if not r.get("valid"):
            bad(subject, profile, scenario, rnd, item, f"statuses {r.get('statuses')}")
            continue
        date = measured_at(path)
        for kpi in ("lcp", "tbt"):
            if r.get(kpi + "_ms") is not None:
                row(subject, profile, scenario, "", item, kpi, rnd, round(r[kpi + "_ms"], 1), "ms", date)
        for kpi in ("html", "client_js"):
            row(subject, profile, scenario, "", item, kpi + "_bytes", rnd, round(r[kpi + "_bytes"] / 1024, 2), "KiB", date)
            row(subject, profile, scenario, "", item, kpi + "_bytes", rnd, round(r[kpi + "_gzip_bytes"] / 1024, 2), "KiB gzip", date)
        if r.get("hydrated") is not None:
            row(subject, profile, scenario, "", item, "hydrated", rnd, "yes" if r["hydrated"] else "no", "yes/no", date)

for path in sorted(glob.glob(f"{OUT}/raw/*/*/cache-behavior/r*/cache.json")):
    subject, profile, scenario, rnd, _ = split(path)
    c, date = load(path), measured_at(path)
    hyd_path = os.path.join(os.path.dirname(path), "hydrate.json")
    h = load(hyd_path) if os.path.exists(hyd_path) else {}
    for name, page in CACHE_PAGES.items():
        item = f"cache:{page}"
        hd = c["headers"].get(name, {})
        row(subject, profile, scenario, "", item, "cache_headers", rnd, hd.get("cache-control") or "", "header", date)
        row(subject, profile, scenario, "", item, "conditional_get", rnd, hd.get("conditional_status") or "no etag", "status", date)
        n = c["nonce"].get(name)
        if n:
            row(subject, profile, scenario, "", item, "csp_from_cache", rnd,
                {True: "yes", False: "no", None: "n/a"}[n["header_allows_html_nonces"]], "yes/no", date)
        hy = h.get(name)
        if hy:
            row(subject, profile, scenario, "", item, "hydrated_from_cache", rnd, "yes" if hy["hit"]["hydrated"] else "no", "yes/no", date)
    for name, iso in c["isolation"].items():
        row(subject, profile, scenario, "", f"cache:{CACHE_PAGES[name]}", "user_isolation", rnd, iso["wrong_user"], "wrong answers", date)
    for page, isr in {"/isr": c["isr"], **c.get("isr_variants", {})}.items():
        for kpi, key in (("isr_age_p50", "steady_age_ms_p50"), ("isr_age_max", "steady_age_ms_max")):
            if isr.get(key) is not None:
                row(subject, profile, scenario, "", f"cache:{page}", kpi, rnd, isr[key], "ms", date)
    pub = c["publish"]
    if "error" in pub:
        bad(subject, profile, scenario, rnd, "cache:/tagged", pub["error"])
    else:
        for kpi, key, unit in PUBLISH_KPIS:
            if pub.get(key) is not None:
                row(subject, profile, scenario, "", "cache:/tagged", kpi, rnd, pub[key], unit, date)
    for name, mh in c["miss_hit"].items():
        row(subject, profile, scenario, "", f"cache:{CACHE_PAGES[name]}", "miss_latency", rnd, mh["miss_ms_p50"], "ms", date)
        row(subject, profile, scenario, "", f"cache:{CACHE_PAGES[name]}", "hit_latency", rnd, mh["hit_ms_p50"], "ms", date)

for path in sorted(glob.glob(f"{OUT}/raw/*/*/startup/r*/starts.jsonl")):
    subject, profile, scenario, rnd, _ = split(path)
    starts = [json.loads(line) for line in open(path) if line.strip()]
    failed = [s for s in starts if "error" in s or "start_to_first_query_ms" not in s]
    for s in failed:
        bad(subject, profile, "startup", rnd, f"start {s.get('start')}", s.get("error", "no first page"))
    good = [s for s in starts if s not in failed]
    part = good[0]["part"] if good else "render"
    for kpi, key, unit in STARTUP_KPIS:
        values = [s[key] for s in good if s.get(key) is not None]
        if values:
            row(subject, profile, "startup", "", f"{part}:/health" if kpi == "start_to_ready" else f"{part}:/",
                kpi, rnd, round(statistics.median(values), 2), unit, measured_at(path))

for name, img in images.items():
    row(img["subject"], img.get("profile", "default"), "startup", "", f"{img['part']}:image", "image_size", "1",
        round(img["size_bytes"] / 2**20, 1), "MiB", measured_at(f"{OUT}/images/{name}.json"))

# Summary rows: median, min and max over the rounds of each numeric KPI.
groups = {}
for r in rows:
    if isinstance(r["value"], (int, float)) and r["kpi"] != "image_size":
        groups.setdefault(tuple(r[k] for k in ("subject", "profile", "scenario", "condition", "item", "kpi", "unit")), []).append(r)
for key, members in groups.items():
    subject, profile, scenario, condition, item, kpi, unit = key
    values, date = [m["value"] for m in members], max(m["measured_at"] for m in members)
    digits = 4 if kpi == "fetches_per_request" else 3
    for name, value in (("median", statistics.median(values)), ("min", min(values)), ("max", max(values))):
        row(subject, profile, scenario, condition, item, kpi, name, round(value, digits), unit, date)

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
# A campaign on several VMs (merge.py): each VM's machine and A/A test.
vms = load(f"{OUT}/vms.json") if os.path.exists(f"{OUT}/vms.json") else None
parity = {os.path.basename(p)[:-5]: load(p)["ok"] for p in glob.glob(f"{OUT}/parity/*.json")}
browser_version = next((load(p).get("browser") for p in glob.glob(f"{OUT}/raw/*/*/browser/r*/*.json")), None)
manifest = {
    "campaign": CAMPAIGN, "category": "web", "spec_version": 2, "harness_commit": machine.get("harness_commit"),
    "machine": {"provider": "gcp" if machine.get("zone") else None, "type": machine.get("machine_type"),
                "zone": machine.get("zone"), "cpu_model": machine.get("cpu_model"), "kernel": machine.get("kernel"),
                "cmdline": machine.get("cmdline"), "docker": machine.get("docker"), "docker_host": machine.get("docker_host"),
                "load_generators": {"wrk": sh("docker run --rm web-tools sh -c 'wrk -v 2>&1 | head -1'"),
                                    "oha": sh("docker run --rm web-tools oha --version")},
                "browser": browser_version},
    # The campaign's runtimes (METHOD.md, section 2): first, or the one runtime every subject shares.
    "runtimes": machine.get("runtimes", "first"),
    "anchors": ["react-floor", "putnami-web"],
    "aa": aa,
    "vms": vms,
    "parity": parity,
    "rates": load(f"{OUT}/rates.json") if os.path.exists(f"{OUT}/rates.json") else None,
    "subjects": {n: {"versions": i["versions"], "image": i["image"], "image_size_bytes": i["size_bytes"]} for n, i in images.items()},
    "harness": {"cores": machine.get("cores"), "load": machine.get("load")},
}
with open(f"{OUT}/manifest.json", "w") as f:
    json.dump(manifest, f, indent=1)


# Human summary.
def med(subject, profile, scenario, item, kpi, unit=None, fmt="{:.1f}"):
    vals = {r["round"]: r["value"] for r in rows if (r["subject"], r["profile"], r["scenario"], r["item"], r["kpi"]) ==
            (subject, profile, scenario, item, kpi) and (unit is None or r["unit"] == unit) and r["round"] in ("median", "min", "max")}
    if not vals:
        last = [r["value"] for r in rows if (r["subject"], r["profile"], r["scenario"], r["item"], r["kpi"]) == (subject, profile, scenario, item, kpi)]
        return str(last[-1]) if last else "-"
    return f"{fmt.format(vals['median'])} ({fmt.format(vals['min'])}-{fmt.format(vals['max'])})"


cells = sorted({(r["subject"], r["profile"]) for r in rows if r["kpi"] != "image_size"})
profiles = {}
for s_, p_ in cells:
    profiles.setdefault(s_, set()).add(p_)
# The compared profile of a subject, its floor-pair side (web/SPEC.md, "Pairs"): minimal when it has one.
compared = {s_: "minimal" if "minimal" in ps else "default" for s_, ps in profiles.items()}
compared_cells = [(s_, p_) for s_, p_ in cells if compared[s_] == p_]


def floor_of(subject):
    """The React floor on the subject's runtime: react-floor on Bun, react-floor-node on Node.js; None when the
    images do not record the runtime."""
    runtime = next((i["versions"].get("runtime", "") for i in images.values() if i["subject"] == subject), "")
    return "react-floor" if runtime.startswith("bun") else "react-floor-node" if runtime.startswith("node") else None
items = lambda part: [f"{part}:{p}" for p in (["/health", "/", "/table/100", "/table/1000", "/nested/a/b/c", "/stream"] if part == "render"
                                               else list(CACHE_PAGES.values()) + [PATHS["user-one"]])]
lines = [f"# Summary of {CAMPAIGN}", ""]
pct = lambda v: f"{v:.2%}" if v is not None else "n/a"
aa_line = lambda a: (f"{a['valid_passes']} valid passes of {a['passes']}, gap between A and B {pct(a.get('gap'))}"
                     f" (at most {a.get('bound', 0.03):.0%}): {'passed' if a.get('passed') else 'FAILED'},"
                     f" spread {pct(a.get('spread'))}")
if aa:
    lines += [f"A/A: {aa_line(aa)}", ""]
if vms:
    lines += [f"{len(vms)} VMs, one A/A test each:", ""]
    lines += [f"- {v['vm']} ({', '.join(v['scenarios'])}; rounds {', '.join(r[1:] for r in v['rounds'])}): "
              + (f"A/A {aa_line(v['aa'])}" if v.get("aa") else "no A/A") for v in vms] + [""]
lines += ["Parity: " + ", ".join(f"{k} {'ok' if v else 'FAILED'}" for k, v in sorted(parity.items())), ""]
lines += ["## parity probe (report only)", "", "Pages of the parity check that send each header; compressed: the"
          " Content-Encoding a browser's Accept-Encoding gets; scripts encoded unasked: scripts sent compressed to a"
          " request with no Accept-Encoding.", "",
          "| check | etag | x-powered-by | set-cookie | security headers | HEAD / | OPTIONS / | compressed | scripts encoded unasked"
          " | log lines per request |", "|---|---|---|---|---|---|---|---|---|---|"]
for path in sorted(glob.glob(f"{OUT}/parity/*.json")):
    d = load(path)
    pr, n = d.get("probe"), sum(1 for v in d.get("pages", {}).values() if "headers" in v)
    if pr:
        lines.append(f"| {os.path.basename(path)[:-5]} | " + " | ".join(f"{len(pr.get(k, []))}/{n}" for k in ("etag", "x_powered_by", "set_cookie", "security_headers"))
                     + f" | {pr.get('head', {}).get('status', '-')} | {pr.get('options', {}).get('status', '-')}"
                     + f" | {', '.join(sorted(set(pr['compressed'].values()))) or 'none'} | {len(pr.get('scripts_encoded_unasked', []))}"
                     f" | {d.get('log_lines_per_request', '-')} |")
lines.append("")


def table(title, scenario, kpi, part, unit=None, fmt="{:.1f}"):
    """One row per compared cell (the floor pair), one column per page."""
    its = [i for i in items(part) if any(r["item"] == i and r["scenario"] == scenario and r["kpi"] == kpi for r in rows)]
    if not its:
        return []
    out = [f"## {title}", "", "| subject | profile | " + " | ".join(i.split(":", 1)[1] for i in its) + " |", "|---|---|" + "---|" * len(its)]
    for s, p in compared_cells:
        if any(r["subject"] == s and r["profile"] == p and r["scenario"] == scenario and r["kpi"] == kpi for r in rows):
            out.append(f"| {s} | {p} | " + " | ".join(med(s, p, scenario, i, kpi, unit, fmt) for i in its) + " |")
    return out + [""]


for part, name in (("render", "part A"), ("cache", "part B")):
    for scenario in ("runtime", "runtime-quota"):
        for kpi, fmt in (("cpu_per_request", "{:.0f}"), ("peak_rps", "{:.0f}"), ("memory_under_load", "{:.0f}"),
                         ("bytes_per_request", "{:.1f}"), ("fetches_per_request", "{:.4f}")):
            lines += table(f"{name}, {scenario}: {kpi}, median (min-max)", scenario, kpi, part, fmt=fmt)
    for kpi in ("latency_p50", "latency_p99"):
        lines += table(f"{name}, fixed-rate: {kpi} ms", "fixed-rate", kpi, part, fmt="{:.2f}")
    for kpi in ("ttfb", "first_content", "last_byte"):
        lines += table(f"{name}, timing: {kpi} ms", "timing", kpi, part, fmt="{:.2f}")


VARIANT_KPIS = (("runtime", "cpu_per_request", "cpu_per_request µs", "{:.0f}"), ("runtime", "peak_rps", "peak_rps", "{:.0f}"),
                ("runtime", "bytes_per_request", "bytes_per_request KiB", "{:.1f}"),
                ("runtime", "fetches_per_request", "fetches_per_request", "{:.4f}"),
                ("cache-behavior", "isr_age_p50", "isr_age_p50 ms", "{:.0f}"), ("cache-behavior", "isr_age_max", "isr_age_max ms", "{:.0f}"))
for page, variants in VARIANTS.items():
    measured = [(s, p) for s, p in compared_cells if any(r["subject"] == s and r["profile"] == p and r["item"] in
                                                         [f"cache:{v}" for v in variants] for r in rows)]
    if measured:
        lines += [f"## part B, variants of {page}: median (min-max)", "", "The page and its variants in one subject (web/SPEC.md,"
                  " \"Variants of a page\").", "", "| subject | profile | page | " + " | ".join(k[2] for k in VARIANT_KPIS) + " |",
                  "|---|---|---|" + "---|" * len(VARIANT_KPIS)]
        lines += [f"| {s} | {p} | {v} | " + " | ".join(med(s, p, sc, f"cache:{v}", k, fmt=f) for sc, k, _, f in VARIANT_KPIS) + " |"
                  for s, p in measured for v in (page, *variants)] + [""]


def median_of(subject, profile, scenario, item, kpi):
    return next((r["value"] for r in rows if (r["subject"], r["profile"], r["scenario"], r["item"], r["kpi"], r["round"]) ==
                 (subject, profile, scenario, item, kpi, "median")), None)


# From React to the defaults (web/SPEC.md, "Pairs"): the floor of the subject's runtime, then each of its
# profiles, on the representative pages; then the price of the defaults, the differences of the medians.
ORDER = ("bare", "minimal", "default")
STEPS = (("default", "minimal"), ("minimal", "bare"))
for part, name in (("render", "part A"), ("cache", "part B")):
    its = SAMPLE[part]
    ladder, price = [], []
    for subject in sorted(s_ for s_, ps in profiles.items() if len(ps) > 1):
        own = [(subject, p_) for p_ in ORDER if p_ in profiles[subject]]
        if not any(median_of(s_, p_, "runtime", i, "cpu_per_request") is not None for s_, p_ in own for i in its):
            continue
        floor = floor_of(subject)
        for s_, p_ in ([(floor, "default")] if floor else []) + own:
            if any(median_of(s_, p_, "runtime", i, "cpu_per_request") is not None for i in its):
                ladder.append(f"| {subject} | {s_} {p_} | " + " | ".join(med(s_, p_, "runtime", i, "cpu_per_request", fmt="{:.0f}") for i in its) + " |")
        for high, low in STEPS:
            diffs = [(median_of(subject, high, "runtime", i, "cpu_per_request"), median_of(subject, low, "runtime", i, "cpu_per_request")) for i in its]
            if any(h is not None and lo is not None for h, lo in diffs):
                price.append(f"| {subject} | {high} − {low} | "
                             + " | ".join(f"{h - lo:+.0f}" if h is not None and lo is not None else "-" for h, lo in diffs) + " |")
    if ladder:
        lines += [f"## {name}, from React to the defaults: runtime cpu_per_request µs, median (min-max)", "",
                  "| subject | step | " + " | ".join(i.split(":", 1)[1] for i in its) + " |", "|---|---|" + "---|" * len(its)] + ladder + [""]
    if price:
        lines += [f"## {name}, price of the defaults: runtime cpu_per_request µs, difference of the medians", "",
                  "| subject | profiles | " + " | ".join(i.split(":", 1)[1] for i in its) + " |", "|---|---|" + "---|" * len(its)] + price + [""]
lines += ["## browser, median of the rounds", "", "Compare the pages of one class at a time (web/SPEC.md, \"Page classes\").", "",
          "| class | page | subject | profile | lcp ms | tbt ms | html KiB gzip | js KiB gzip | hydrated |", "|---|---|---|---|---|---|---|---|---|"]
for i, cls in PAGE_CLASS.items():
    for s, p in cells:
        if any(r["subject"] == s and r["profile"] == p and r["scenario"] == "browser" and r["item"] == i for r in rows):
            lines.append(f"| {cls} | {i} | {s} | {p} | " + " | ".join(med(s, p, "browser", i, k, u, f) for k, u, f in (
                ("lcp", None, "{:.0f}"), ("tbt", None, "{:.0f}"), ("html_bytes", "KiB gzip", "{:.1f}"),
                ("client_js_bytes", "KiB gzip", "{:.1f}"), ("hydrated", None, "{}"))) + " |")
lines += ["", "## cache-behavior, last round", "",
          "Publication: the rebuild is paid by the `POST`, the first `GET` or the background; the `POST` is timed, never compared;"
          " rebuild CPU includes the `POST`; 64 readers: rebuild equivalents, about 1 for one rebuild, up to 64 for one per reader"
          " (web/SPEC.md, \"Publication\").", "",
          "| subject | profile | wrong user | isr age p50 ms | headers of /user/cached | rebuilt by | post ms | first get ms"
          " | rebuild CPU µs | 64 readers: rebuild equivalents | 64 readers: p50 / max ms |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for s, p in cells:
    last = lambda item, kpi: next((r["value"] for r in reversed(rows) if (r["subject"], r["profile"], r["scenario"], r["item"], r["kpi"]) ==
                                   (s, p, "cache-behavior", item, kpi) and r["round"] not in ("median", "min", "max")), "-")
    if last("cache:/user/cached", "user_isolation") != "-":
        lines.append(f"| {s} | {p} | {last('cache:/user/cached', 'user_isolation')} | {last('cache:/isr', 'isr_age_p50')}"
                     f" | `{last('cache:/user/cached', 'cache_headers')}`"
                     f" | {last('cache:/tagged', 'publish_rebuild_paid_by')} | {last('cache:/tagged', 'publish_post')}"
                     f" | {last('cache:/tagged', 'publish_first_get')} | {last('cache:/tagged', 'publish_rebuild_cpu')}"
                     f" | {last('cache:/tagged', 'publish_rebuild_equivalents')}"
                     f" | {last('cache:/tagged', 'publish_burst_latency_p50')} / {last('cache:/tagged', 'publish_burst_latency_max')} |")
lines += ["", "## cache-behavior: the answer to If-None-Match, last round", "",
          "One request per page with the `ETag` of its last answer: `304`, a full `200`, or `no etag` when the page sends"
          " none. The runtime load sends no `If-None-Match`: there, every answer is a full `200` (web/SPEC.md, \"Pairs\").", "",
          "| subject | profile | " + " | ".join(CACHE_PAGES.values()) + " |", "|---|---|" + "---|" * len(CACHE_PAGES)]
for s, p in cells:
    answers = [next((r["value"] for r in reversed(rows) if (r["subject"], r["profile"], r["scenario"], r["item"], r["kpi"]) ==
                     (s, p, "cache-behavior", f"cache:{pg}", "conditional_get")), None) for pg in CACHE_PAGES.values()]
    if any(a is not None for a in answers):
        lines.append(f"| {s} | {p} | " + " | ".join(str(a) if a is not None else "-" for a in answers) + " |")
lines += ["", "## startup, median of the rounds' medians (min-max)", "", "| subject | profile | start_to_ready ms | start_to_first_query ms | first_request ms | memory_idle MiB |", "|---|---|---|---|---|---|"]
for s, p in cells:
    if any(r["subject"] == s and r["profile"] == p and r["scenario"] == "startup" and r["kpi"] != "image_size" for r in rows):
        part = "render" if any(r["subject"] == s and r["item"].startswith("render:") for r in rows) else "cache"
        lines.append(f"| {s} | {p} | " + " | ".join(med(s, p, "startup", f"{part}:/health" if k == "start_to_ready" else f"{part}:/", k)
                                                     for k, _, _ in STARTUP_KPIS) + " |")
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
