"""Fixed rate on one page: a wrk warm-up, a wait until the service is idle, then oha at a fixed rate.

usage: rate.py <service container id> <url> <rate> <pattern> <out.json> [uid-cookie-users]
oha runs open loop for RATE_S seconds (default 20) with 64 connections and latency correction: a
request that waits for a connection counts that wait. At the end of the window, oha waits for the
requests in flight (-w): without it, it aborts them and counts each as an error. Every client sends
the same browser User-Agent and no Accept-Encoding. With a user count, wrk's warm-up goes through
the users in turn and oha sends the cookie uid=1: oha cannot rotate a header.
oha does not keep the bodies, so the shape of the answers is checked in two ways. After the window, one
more request, with oha's headers, must answer 200 with a body that matches <pattern> (the Lua pattern
of lib.sh pattern_of). The window's answers must then average that body's size, within SIZE_TOLERANCE
(2 %): a page that changes per request changes by a few bytes (a time, a counter), and a wrong page, such
as a fallback, differs by its content.
Valid: every answer 200, no error, oha reached 95 % of the rate, the answer after the window has the
right shape, and the window's answers have its size. Writes one JSON object.
"""
import json
import os
import re
import urllib.error
import urllib.request
import subprocess
import sys
import time

import cgroup

svc_id, url, rate, pattern, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5]
users = int(sys.argv[6]) if len(sys.argv) > 6 else 0
WARMUP_S = int(os.environ.get("WARMUP_S", "5"))
RATE_S = int(os.environ.get("RATE_S", "20"))
THREADS = int(os.environ.get("WRK_THREADS", "2"))
UA = os.environ["UA"]
SIZE_TOLERANCE = 0.02


def lua_to_re(p):
    """A Lua pattern of pattern_of as a Python regex: a leading ^ anchors, . is any character, %x is the
    character x, and every other character is itself."""
    out, i = ("^", 1) if p.startswith("^") else ("", 0)
    while i < len(p):
        if p[i] == "%" and i + 1 < len(p):
            out, i = out + re.escape(p[i + 1]), i + 2
        else:
            out, i = out + ("." if p[i] == "." else re.escape(p[i])), i + 1
    return out


def fetch():
    """One request with oha's headers: (status, body)."""
    headers = {"User-Agent": UA, "Accept-Encoding": "identity"}
    if users:
        headers["Cookie"] = "uid=1"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


svc = cgroup.of_container(svc_id)
if svc is None:
    sys.exit(f"no cgroup for container {svc_id}")
warm = ["wrk", f"-t{THREADS}", "-c64", f"-d{WARMUP_S}s", "--timeout=30s", "-H", f"User-Agent: {UA}"]
if users:
    warm += ["-s", "/w/users.lua", url, "--", "expect=200", "pattern=.", f"users={users}", f"threads={THREADS}"]
else:
    warm += [url]
subprocess.run(warm, capture_output=True)
# The warm-up leaves up to 64 requests in flight: wait until the service uses under 1 % of a CPU (30 s at most).
for _ in range(60):
    a = svc.usage_usec()
    time.sleep(0.5)
    if svc.usage_usec() - a < 5000:
        break

cmd = ["oha", "-z", f"{RATE_S}s", "-w", "-q", f"{rate:g}", "-c", "64", "--latency-correction", "--no-tui",
       "--output-format", "json", "-H", f"User-Agent: {UA}", "-H", "Accept-Encoding: identity"]
if users:
    cmd += ["-H", "Cookie: uid=1"]
proc = subprocess.run(cmd + [url], capture_output=True, text=True)
after_status, after_body = fetch()
report = {"rate": rate, "url": url, "users": users, "pattern": pattern,
          "after": {"status": after_status, "body_bytes": len(after_body)}}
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
    if set(statuses) - {"200"}:
        invalid.append(f"unexpected statuses {statuses}")
    if errors:
        invalid.append(f"errors {errors}")
    if achieved < 0.95 * rate:
        invalid.append(f"{achieved:.1f} answers/s for a rate of {rate:g}")
    if after_status != 200 or not re.search(lua_to_re(pattern), after_body.decode("utf-8", "replace")):
        invalid.append(f"the answer after the window has the wrong shape (status {after_status}, {len(after_body)} bytes)")
    else:
        size = summary.get("sizePerRequest")
        if size is not None and abs(size - len(after_body)) > SIZE_TOLERANCE * len(after_body):
            invalid.append(f"the window's answers average {size:.0f} bytes, a right answer has {len(after_body)}")
    report.update(
        latency_p50_ms=pct["p50"] * 1000 if pct.get("p50") is not None else None,
        latency_p99_ms=pct["p99"] * 1000 if pct.get("p99") is not None else None,
        achieved_rps=achieved, statuses=statuses, errors=errors, summary=summary,
        valid=not invalid, invalid=invalid)
with open(out, "w") as f:
    json.dump(report, f, indent=1)
