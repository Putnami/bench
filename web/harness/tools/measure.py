"""Measure one route: one request alone, a warm-up, a wait until the service is idle, then the measured
window, with the cgroup counters read around it. The request alone fills a cache on one miss: 64 misses
at once, on one CPU, can take longer than the warm-up, and the window would then measure misses, not
hits (SPEC.md, part B). The warm-up leaves up to 64 requests in flight: without the wait, the service
would spend the window's CPU on them, and their answers would not count.

usage: measure.py <service container id> <out.json> -- <wrk arguments>
Reads the service's cgroup CPU time (cgroup.py: cpu.stat usage_usec, or cpuacct.usage on cgroup v1)
before and after the window, and its own cgroup's for the load generator. The service's peak memory
comes from memory.peak (memory.max_usage_in_bytes on cgroup v1) reset at the start of the window
(Linux 6.12 or later on cgroup v2); where the reset is refused, from the current memory sampled
every 100 ms. Per core, the share of the window spent busy and stolen by the hypervisor,
from the host's /proc/stat. Writes one JSON object.
wrk's timeout is WRK_TIMEOUT_S (default 30, the spec's request deadline): wrk counts an answer slower
than it as a timeout, not a latency, and a timeout invalidates the pass.
"""
import json
import os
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
    # One GET with the wrk arguments' headers, answered or failed within the request deadline.
    url = next(a for a in args if a.startswith("http"))
    headers = dict(args[i + 1].split(": ", 1) for i, a in enumerate(args[:-1]) if a == "-H")
    t = time.monotonic()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=TIMEOUT_S) as r:
            r.read()
            status = r.status
    except urllib.error.HTTPError as e:
        status = e.code
    except OSError as e:
        status = f"error: {e}"
    return {"status": status, "seconds": round(time.monotonic() - t, 3)}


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
    svc, me = cgroup.of_container(svc_id), cgroup.own()
    if svc is None:
        sys.exit(f"no cgroup for container {svc_id}")

    primed = prime(wrk_args)
    warm, warm_text = wrk(WARMUP_S, wrk_args)
    idle_wait_s = wait_idle(svc)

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
