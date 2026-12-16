"""Measure one route: one request alone (GET routes), a warm-up, a wait until the service is idle, then
the measured window, with the cgroup counters read around it (METHOD.md, section 4). The warm-up leaves up
to 64 requests in flight: without the wait, the service would spend the window's CPU on them, and their
answers would not count.

usage: measure.py <service container id> <postgres container id> <out.json> -- <wrk arguments>
Reads the service's and PostgreSQL's cgroup cpu.stat (usage_usec) before and after the window, and
its own cgroup's for the load generator. The service's peak memory comes from memory.peak reset at
the start of the window (Linux 6.12 or later); where the reset is refused, from memory.current
sampled every 100 ms. Per core, the share of the window spent busy and stolen by the hypervisor,
from the host's /proc/stat. Writes one JSON object.
wrk's timeout is WRK_TIMEOUT_S (default 30, the spec's request deadline): wrk counts an answer slower
than it as a timeout, not a latency, and a timeout invalidates the pass. wrk times each request with the
wall clock, so a step of that clock during the window (a virtual machine's time sync) turns each answer
in flight into a timeout or a false latency: the pass records the step and is invalid when it passes 50 ms.
"""
import glob
import json
import os
import subprocess
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
import time

WARMUP_S = int(os.environ.get("WARMUP_S", "5"))
MEASURE_S = int(os.environ.get("MEASURE_S", "20"))
THREADS = int(os.environ.get("WRK_THREADS", "2"))
CONNS = int(os.environ.get("WRK_CONNS", "64"))
TIMEOUT_S = int(os.environ.get("WRK_TIMEOUT_S", "30"))
GEN_MAX = float(os.environ.get("GEN_MAX", "0.8"))


def cgroup_of(container_id):
    for path in (f"/host/cgroup/system.slice/docker-{container_id}.scope", f"/host/cgroup/docker/{container_id}"):
        if os.path.isdir(path):
            return path
    found = glob.glob(f"/host/cgroup/**/*{container_id}*", recursive=True)
    dirs = [p for p in found if os.path.isdir(p)]
    if not dirs:
        sys.exit(f"no cgroup for container {container_id}")
    return min(dirs, key=len)


def usage_usec(cgroup):
    with open(os.path.join(cgroup, "cpu.stat")) as f:
        for line in f:
            key, value = line.split()
            if key == "usage_usec":
                return int(value)
    raise RuntimeError(f"no usage_usec in {cgroup}")


def read_int(path):
    with open(path) as f:
        return int(f.read().split()[0])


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


def prime(args):
    # One request alone, as the public method asks: a GET with the wrk arguments' URL, answered or failed
    # within the request deadline. A POST route gets none, nor a route whose script picks the path (get):
    # a GET of the URL there is another route.
    url = next(a for a in args if a.startswith("http"))
    if any(a == "method=POST" for a in args) or urllib.parse.urlparse(url).path in ("", "/"):
        return None
    t = time.monotonic()
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_S) as r:
            r.read()
            status = r.status
    except urllib.error.HTTPError as e:
        status = e.code
    except OSError as e:
        status = f"error: {e}"
    return {"status": status, "seconds": round(time.monotonic() - t, 3)}


def wait_idle(svc):
    # Until the service uses under 1 % of a CPU over 0.5 s, 30 s at most. Returns the wait.
    t = time.monotonic()
    for _ in range(60):
        a = usage_usec(svc)
        time.sleep(0.5)
        if usage_usec(svc) - a < 5000:
            break
    return round(time.monotonic() - t, 2)


def main():
    sep = sys.argv.index("--")
    svc_id, pg_id, out = sys.argv[1:sep]
    wrk_args = sys.argv[sep + 1:]
    svc, pg, me = cgroup_of(svc_id), cgroup_of(pg_id), "/sys/fs/cgroup"

    primed = prime(wrk_args)
    warm, warm_text = wrk(WARMUP_S, wrk_args)
    idle_wait_s = wait_idle(svc)

    # Peak memory over the window: reset memory.peak on an open descriptor, or sample.
    samples, stop = [], threading.Event()
    peak_fd, memory_method = None, "memory.peak reset"
    try:
        peak_fd = open(os.path.join(svc, "memory.peak"), "r+")
        peak_fd.write("0\n")
        peak_fd.flush()
    except OSError:
        peak_fd, memory_method = None, "memory.current sampled every 100 ms"

    def sample():
        while not stop.is_set():
            samples.append(read_int(os.path.join(svc, "memory.current")))
            stop.wait(0.1)

    sampler = threading.Thread(target=sample, daemon=True)
    load_before = loadavg()
    c0 = cpu_ticks()
    s0, p0, g0, t0 = usage_usec(svc), usage_usec(pg), usage_usec(me), time.monotonic_ns()
    wall0 = time.time_ns()
    sampler.start()
    res, text = wrk(MEASURE_S, wrk_args)
    wall1 = time.time_ns()
    s1, p1, g1, t1 = usage_usec(svc), usage_usec(pg), usage_usec(me), time.monotonic_ns()
    cores = per_core(c0, cpu_ticks())
    stop.set()
    sampler.join()
    load_after = loadavg()
    if peak_fd is not None:
        peak_fd.seek(0)
        memory_peak = int(peak_fd.read().split()[0])
    else:
        memory_peak = max(samples) if samples else None

    window_us = (t1 - t0) / 1000
    clock_step_ms = ((wall1 - wall0) - (t1 - t0)) / 1e6
    report = {"wrk_output": text, "prime": primed, "warmup": warm, "idle_wait_s": idle_wait_s,
              "memory_method": memory_method}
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
        if abs(clock_step_ms) > 50:
            invalid.append(f"the wall clock stepped {clock_step_ms:+.0f} ms in the window: wrk's latencies and timeouts are wrong")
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
            memory_under_load_mib=memory_peak / 2**20 if memory_peak else None,
            service_cpu_usec=s1 - s0,
            postgres_cpu_usec=p1 - p0,
            generator_cpu_usec=g1 - g0,
            window_us=window_us,
            clock_step_ms=clock_step_ms,
            generator_share=gen_share,
            postgres_cores=(p1 - p0) / window_us,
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
