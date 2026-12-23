"""Fixed rate on one route: a wrk warm-up, a wait until the service is idle, then oha at a fixed rate.

usage: rate.py <service container id> <out.json> <rate> <expect> <pattern> <url> [--method POST] [--body <file>]
               [--ids <file>] -- <wrk warm-up arguments>
The wrk warm-up arguments are those of the route's runtime pass (runtime.sh): the same script, the same body.
oha runs open loop for RATE_S seconds (default 20) with 64 connections and latency correction: a request
that waits for a connection counts that wait. At the end of the window, oha waits for the requests in flight
(-w): without it, it aborts them and counts each as an error. With --ids (route `get`), oha draws each URL
from the seeded ids (--rand-regex-url), as wrk does.
oha does not keep the bodies, so the shape of the answers is checked in two ways. After the window, one more
request, the same as oha's, must answer <expect> with a body that matches <pattern> (a Lua pattern, as wrk's
scripts take it). The window's answers must then average that body's size, within 2 % or 4 bytes: a task's
title has 1 to 4 digits, and a wrong answer, such as an error body, differs by its content.
Valid: every answer <expect>, no error, oha reached 95 % of the rate, the answer after the window has the
right shape, and the window's answers have its size. Writes one JSON object.
"""
import argparse
import json
import os
import random
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

import cgroup

WARMUP_S = int(os.environ.get("WARMUP_S", "5"))
RATE_S = int(os.environ.get("RATE_S", "20"))
SIZE_TOLERANCE, SIZE_SLACK = 0.02, 4

argv = sys.argv[1:]
wrk_args = argv[argv.index("--") + 1:] if "--" in argv else []
argv = argv[:argv.index("--")] if "--" in argv else argv
p = argparse.ArgumentParser()
for name in ("svc", "out", "rate", "expect", "pattern", "url"):
    p.add_argument(name)
p.add_argument("--method", default="GET")
p.add_argument("--body")
p.add_argument("--ids")
a = p.parse_args(argv)
rate, expect = float(a.rate), int(a.expect)
body = open(a.body, "rb").read() if a.body else None
ids = [line.strip() for line in open(a.ids) if line.strip()] if a.ids else []


def lua_to_re(pattern):
    """A Lua pattern of runtime.sh as a Python regex: %s, %d, %x are classes, %c escapes c, [^...] and [...]
    are sets, and the rest is itself."""
    classes = {"s": r"\s", "d": r"\d", "x": "[0-9a-fA-F]", "a": "[A-Za-z]", "w": r"[A-Za-z0-9]"}
    out, i, in_set = "", 0, False
    while i < len(pattern):
        c = pattern[i]
        if c == "%" and i + 1 < len(pattern):
            n = pattern[i + 1]
            out += classes.get(n, re.escape(n)) if not in_set else (classes.get(n, re.escape(n)).strip("[]"))
            i += 2
            continue
        if c == "[":
            in_set = True
            out += "["
        elif c == "]" and in_set:
            in_set = False
            out += "]"
        elif in_set or c in "^$*+?.":
            out += c
        elif c == "-":
            out += "*?"
        else:
            out += re.escape(c)
        i += 1
    return out


def target():
    """The URL of one request: a random seeded task for --ids."""
    return a.url + random.choice(ids) if ids else a.url


def fetch():
    """One request, as oha sends it: (status, body)."""
    headers = {"Content-Type": "application/json"} if body is not None else {}
    req = urllib.request.Request(target(), data=body, method=a.method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


svc = cgroup.of_container(a.svc)
if svc is None:
    sys.exit(f"no cgroup for container {a.svc}")
subprocess.run(["wrk", f"-t{os.environ.get('WRK_THREADS', '2')}", "-c64", f"-d{WARMUP_S}s", "--timeout=30s", *wrk_args],
               capture_output=True)
# The warm-up leaves up to 64 requests in flight: wait until the service uses under 1 % of a CPU (30 s at most).
for _ in range(60):
    before = svc.usage_usec()
    time.sleep(0.5)
    if svc.usage_usec() - before < 5000:
        break

cmd = ["oha", "-z", f"{RATE_S}s", "-w", "-q", f"{rate:g}", "-c", "64", "--latency-correction", "--no-tui",
       "--output-format", "json", "-m", a.method]
if body is not None:
    cmd += ["-D", a.body, "-T", "application/json"]
if ids:
    # rand_regex draws one alternative per request. oha treats a dot as a dot ("dot is disabled"), and
    # escaping it sends a backslash in the host: the URL and the ids hold no other special character.
    cmd += ["--rand-regex-url", a.url + "(" + "|".join(ids) + ")"]
else:
    cmd += [a.url]
proc = subprocess.run(cmd, capture_output=True, text=True)
after_status, after_body = fetch()
report = {"rate": rate, "url": a.url, "method": a.method, "expect": expect, "pattern": a.pattern,
          "random_ids": len(ids), "after": {"status": after_status, "body_bytes": len(after_body)}}
try:
    o = json.loads(proc.stdout)
except json.JSONDecodeError:
    report.update(valid=False, invalid=["oha printed no JSON: " + (proc.stdout + proc.stderr)[-500:]])
else:
    summary, pct = o["summary"], o.get("latencyPercentiles") or {}
    statuses = {str(k): v for k, v in (o.get("statusCodeDistribution") or {}).items()}
    errors = o.get("errorDistribution") or {}
    answers = sum(statuses.values())
    achieved = answers / summary["total"] if summary.get("total") else 0
    invalid = []
    if set(statuses) - {str(expect)}:
        invalid.append(f"unexpected statuses {statuses}")
    if errors:
        invalid.append(f"errors {errors}")
    if achieved < 0.95 * rate:
        invalid.append(f"{achieved:.1f} answers/s for a rate of {rate:g}")
    if after_status != expect or not re.search(lua_to_re(a.pattern), after_body.decode("utf-8", "replace")):
        invalid.append(f"the answer after the window has the wrong shape (status {after_status}, {len(after_body)} bytes)")
    else:
        size = summary.get("sizePerRequest")
        if size is not None and abs(size - len(after_body)) > max(SIZE_TOLERANCE * len(after_body), SIZE_SLACK):
            invalid.append(f"the window's answers average {size:.0f} bytes, a right answer has {len(after_body)}")
    report.update(
        latency_p50_ms=pct["p50"] * 1000 if pct.get("p50") is not None else None,
        latency_p99_ms=pct["p99"] * 1000 if pct.get("p99") is not None else None,
        achieved_rps=achieved, answers=answers, statuses=statuses, errors=errors, summary=summary,
        valid=not invalid, invalid=invalid)
with open(a.out, "w") as f:
    json.dump(report, f, indent=1)
