"""Measure one route: one request alone, a warm-up, a wait until the service is idle, then the measured
window, with the cgroup counters read around it. The request alone fills a cache on one miss: 64 misses
at once, on one CPU, can take longer than the warm-up, and the window would then measure misses, not
hits (SPEC.md, part B). A per-user page (users.lua, key users=N) gets one request per user instead,
PREWARM_CONNS (default 16) at a time: the warm-up alone does not reach every user on a slow page. The
warm-up leaves up to 64 requests in flight: without the wait, the service would spend the window's CPU
on them, and their answers would not count.

usage: measure.py <service container id> <out.json> -- <wrk arguments>
Reads the service's cgroup CPU time (cgroup.py: cpu.stat usage_usec, or cpuacct.usage on cgroup v1)
before and after the window, and its own cgroup's for the load generator. The service's peak memory
comes from memory.peak (memory.max_usage_in_bytes on cgroup v1) reset at the start of the window
(Linux 6.12 or later on cgroup v2); where the reset is refused, from the current memory sampled
every 100 ms. Per core, the share of the window spent busy and stolen by the hypervisor,
from the host's /proc/stat. Writes one JSON object.
wrk's timeout is WRK_TIMEOUT_S (default 30, the spec's request deadline): wrk counts an answer slower
than it as a timeout, not a latency, and a timeout invalidates the pass.
With COUNT_FETCHES=1 and the Docker socket mounted (runtime.sh, part B), the calls of fetchRows during the
window: SIGUSR2 to the service before and after it, each answered by a line `bench-fetches <calls>` in its
log (web/SPEC.md, part B). The first call of fetchRows sets that handler, so one request to FETCH_PROBE_URL
(/user/live, which calls fetchRows on every request) comes first, before any signal and before the
request alone. Without an answer to a signal, the count is left out and the report says why.
"""
import concurrent.futures
import datetime
import http.client
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

import cgroup

WARMUP_S = int(os.environ.get("WARMUP_S", "5"))
MEASURE_S = int(os.environ.get("MEASURE_S", "20"))
THREADS = int(os.environ.get("WRK_THREADS", "2"))
CONNS = int(os.environ.get("WRK_CONNS", "64"))
TIMEOUT_S = int(os.environ.get("WRK_TIMEOUT_S", "30"))
GEN_MAX = float(os.environ.get("GEN_MAX", "0.8"))
PREWARM_CONNS = int(os.environ.get("PREWARM_CONNS", "16"))
COUNT_FETCHES = os.environ.get("COUNT_FETCHES") == "1"
FETCH_PROBE_URL = os.environ.get("FETCH_PROBE_URL", "")
DOCKER_SOCK = "/var/run/docker.sock"


def loadavg():
    with open("/proc/loadavg") as f:
        return [float(x) for x in f.read().split()[:3]]


def cpu_ticks():
    # Per-core counters of the host (a container on a Linux host reads the host's /proc/stat):
    # user nice system idle iowait irq softirq steal; guest time is already inside user.
    with open("/proc/stat") as f:
        return {l.split()[0]: [int(x) for x in l.split()[1:9]] for l in f if l[:3] == "cpu" and l[3].isdigit()}


def per_core(before, after):
    cores = {}
    for cpu, a in before.items():
        d = [y - x for x, y in zip(a, after[cpu])]
        total = sum(d)
        if total:
            cores[cpu] = {"busy": round(1 - (d[3] + d[4]) / total, 4), "steal": round(d[7] / total, 4)}
    return cores


def wrk(duration_s, args):
    cmd = ["wrk", f"-t{THREADS}", f"-c{CONNS}", f"-d{duration_s}s", f"--timeout={TIMEOUT_S}s", "--latency", *args]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    result = None
    for line in proc.stdout.splitlines():
        if line.startswith("BENCH "):
            result = json.loads(line[len("BENCH "):])
    return result, proc.stdout + proc.stderr


def script_opts(args):
    """The key=value arguments wrk passes to the Lua script, after "--"."""
    if "--" not in args:
        return {}
    return dict(a.split("=", 1) for a in args[args.index("--") + 1:] if "=" in a)


def get(url, headers):
    """One GET, answered or failed within the request deadline: its status, or the error."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=TIMEOUT_S) as r:
            r.read()
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except OSError as e:
        return f"error: {e}"


def prime(args):
    # One GET with the wrk arguments' headers; for a per-user page, one GET per user, cookie uid=1 to N.
    url = next(a for a in args if a.startswith("http"))
    headers = dict(args[i + 1].split(": ", 1) for i, a in enumerate(args[:-1]) if a == "-H")
    users = int(script_opts(args).get("users", "0"))
    t = time.monotonic()
    if not users:
        return {"status": get(url, headers), "seconds": round(time.monotonic() - t, 3)}
    with concurrent.futures.ThreadPoolExecutor(PREWARM_CONNS) as pool:
        statuses = list(pool.map(lambda uid: get(url, {**headers, "Cookie": f"uid={uid}"}), range(1, users + 1)))
    counts = {}
    for st in statuses:
        counts[str(st)] = counts.get(str(st), 0) + 1
    return {"users": users, "statuses": counts, "seconds": round(time.monotonic() - t, 3)}


class DockerSocket(http.client.HTTPConnection):
    """The Docker Engine API on its Unix socket."""

    def __init__(self):
        super().__init__("localhost", timeout=10)

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(10)
        self.sock.connect(DOCKER_SOCK)


def docker(method, path):
    conn = DockerSocket()
    try:
        conn.request(method, path)
        r = conn.getresponse()
        return r.status, r.read()
    finally:
        conn.close()


def log_lines(body):
    """The lines of a container's log, from the Engine's stream: frames of an 8-byte header and a payload
    for a container without a TTY, raw text with one."""
    if body[:1] in (b"\x00", b"\x01", b"\x02") and body[1:4] == b"\x00\x00\x00":
        out, i = [], 0
        while i + 8 <= len(body):
            size = int.from_bytes(body[i + 4:i + 8], "big")
            out.append(body[i + 8:i + 8 + size])
            i += 8 + size
        body = b"".join(out)
    return body.decode("utf-8", "replace").splitlines()


def fetch_count(svc_id):
    """SIGUSR2 to the service, then the count of its first `bench-fetches <calls>` line logged after the
    signal, within 2 s; None when it prints none."""
    sent = time.time()
    status, _ = docker("POST", f"/containers/{svc_id}/kill?signal=SIGUSR2")
    if status != 204:
        return None
    deadline = time.monotonic() + 2
    while time.monotonic() < deadline:
        time.sleep(0.05)
        _, body = docker("GET", f"/containers/{svc_id}/logs?stdout=1&stderr=1&timestamps=1&tail=1000&since={int(sent) - 1}")
        for line in log_lines(body):
            stamp, _, text = line.partition(" ")
            m = re.match(r"bench-fetches (\d+)\s*$", text)
            if m and logged_at(stamp) >= sent:
                return int(m.group(1))
    return None


def logged_at(stamp):
    # RFC 3339 with nanoseconds, as the Engine writes it: seconds since the epoch.
    m = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d+))?Z$", stamp)
    if not m:
        return 0.0
    whole = datetime.datetime.fromisoformat(m.group(1)).replace(tzinfo=datetime.timezone.utc).timestamp()
    return whole + float("0." + (m.group(2) or "0"))


def counting_ready(svc_id, headers):
    """One request to FETCH_PROBE_URL, so that fetchRows has set its SIGUSR2 handler before any signal, then
    one count: None when the service answers it, else why not."""
    if not os.path.exists(DOCKER_SOCK):
        return f"no Docker socket at {DOCKER_SOCK}"
    if not FETCH_PROBE_URL:
        return "no FETCH_PROBE_URL, the request that sets the handler"
    get(FETCH_PROBE_URL, {**headers, "Cookie": "uid=1"})
    if fetch_count(svc_id) is None:
        return "the service printed no count after a request that calls fetchRows"
    return None


def wait_idle(svc):
    # Until the service uses under 1 % of a CPU over 0.5 s, 30 s at most, as rate.py does. Returns the wait.
    t = time.monotonic()
    for _ in range(60):
        a = svc.usage_usec()
        time.sleep(0.5)
        if svc.usage_usec() - a < 5000:
            break
    return round(time.monotonic() - t, 2)


def main():
    sep = sys.argv.index("--")
    svc_id, out = sys.argv[1:sep]
    wrk_args = sys.argv[sep + 1:]
    # users.lua interleaves its threads: thread k of T sends users k, k + T, k + 2T...
    if "--" in wrk_args:
        wrk_args = wrk_args + [f"threads={THREADS}"]
    svc, me = cgroup.of_container(svc_id), cgroup.own()
    if svc is None:
        sys.exit(f"no cgroup for container {svc_id}")
    headers = dict(wrk_args[i + 1].split(": ", 1) for i, a in enumerate(wrk_args[:-1]) if a == "-H")

    no_count = counting_ready(svc_id, headers) if COUNT_FETCHES else "not asked"
    t_prime = time.monotonic()
    primed = prime(wrk_args)
    warm, warm_text = wrk(WARMUP_S, wrk_args)
    idle_wait_s = wait_idle(svc)
    fetches_before = fetch_count(svc_id) if no_count is None else None

    # Peak memory over the window: reset memory.peak on an open descriptor, or sample.
    samples, stop = [], threading.Event()
    peak_path, memory_method = svc.peak_file()
    peak_fd = None
    try:
        peak_fd = open(peak_path, "r+")
        peak_fd.write("0\n")
        peak_fd.flush()
    except OSError:
        peak_fd, memory_method = None, "current memory sampled every 100 ms"

    def sample():
        while not stop.is_set():
            samples.append(svc.memory_current())
            stop.wait(0.1)

    sampler = threading.Thread(target=sample, daemon=True)
    load_before = loadavg()
    c0 = cpu_ticks()
    s0, g0, t0 = svc.usage_usec(), me.usage_usec(), time.monotonic_ns()
    sampler.start()
    res, text = wrk(MEASURE_S, wrk_args)
    s1, g1, t1 = svc.usage_usec(), me.usage_usec(), time.monotonic_ns()
    prime_to_window_end_s = round(t1 / 1e9 - t_prime, 1)
    cores = per_core(c0, cpu_ticks())
    stop.set()
    sampler.join()
    load_after = loadavg()
    if peak_fd is not None:
        peak_fd.seek(0)
        memory_peak = int(peak_fd.read().split()[0])
    else:
        memory_peak = max(samples) if samples else None
    # After every counter of the window: the count waits for the service's log.
    fetches_after = fetch_count(svc_id) if no_count is None else None
    if no_count is None and (fetches_before is None or fetches_after is None):
        no_count = "the service printed no count around the window"

    window_us = (t1 - t0) / 1000
    report = {"wrk_output": text, "prime": primed, "warmup": warm, "idle_wait_s": idle_wait_s,
              "prime_to_window_end_s": prime_to_window_end_s, "memory_method": memory_method,
              "fetches": fetches_after - fetches_before if no_count is None else None, "fetches_unavailable": no_count}
    if res is None:
        report.update(valid=False, invalid=["wrk printed no result"])
    else:
        expect = next(a.split("=", 1)[1] for a in wrk_args if a.startswith("expect="))
        ok = res["statuses"].get(expect, 0)
        socket_errors = sum(res["errors"][k] for k in ("connect", "read", "write", "timeout"))
        unexpected = res["requests"] - ok
        gen_share = (g1 - g0) / (window_us * THREADS)
        invalid = []
        if unexpected:
            invalid.append(f"{unexpected} unexpected answers {res['statuses']}")
        if res["bad_shape"]:
            invalid.append(f"{res['bad_shape']} bodies of the wrong shape out of {res['sampled']} sampled")
        if socket_errors:
            invalid.append(f"socket errors {res['errors']}")
        if gen_share > GEN_MAX:
            invalid.append(f"load generator at {gen_share:.0%} of its {THREADS} threads")
        if ok == 0:
            invalid.append("no expected answer")
        report.update(
            wrk=res,
            expected_answers=ok,
            cpu_per_request_us=(s1 - s0) / ok if ok else None,
            peak_rps=ok / (res["duration_us"] / 1e6),
            bytes_per_request=res["bytes"] / res["requests"] if res["requests"] else None,
            fetches_per_request=report["fetches"] / ok if ok and report["fetches"] is not None else None,
            memory_under_load_mib=memory_peak / 2**20 if memory_peak else None,
            service_cpu_usec=s1 - s0,
            generator_cpu_usec=g1 - g0,
            window_us=window_us,
            generator_share=gen_share,
            loadavg_before=load_before,
            loadavg_after=load_after,
            cores=cores,
            steal_max=max((c["steal"] for c in cores.values()), default=None),
            valid=not invalid,
            invalid=invalid,
        )
    with open(out, "w") as f:
        json.dump(report, f, indent=1)


if __name__ == "__main__":
    main()
