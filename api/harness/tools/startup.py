"""Start-up poller. Runs before the service container starts, on the probe cores.

usage: startup.py <host> <port> <service container id> <timeout_s>
Prints "polling" once it polls, then polls GET /health every 5 ms until a 200. It then sends the
first real request (GET /tasks?limit=20), retried every 5 ms until a 200, and reads the service's
memory.current 5 s after ready. Prints one JSON line; times are CLOCK_REALTIME nanoseconds, the
clock of Docker's events.
"""
import glob
import http.client
import json
import os
import sys
import time

host, port, container_id, timeout = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4])


def get(path):
    conn = http.client.HTTPConnection(host, port, timeout=2)
    try:
        conn.request("GET", path)
        resp = conn.getresponse()
        resp.read()
        return resp.status
    finally:
        conn.close()


def cgroup_of(cid):
    for path in (f"/host/cgroup/system.slice/docker-{cid}.scope", f"/host/cgroup/docker/{cid}"):
        if os.path.isdir(path):
            return path
    dirs = [p for p in glob.glob(f"/host/cgroup/**/*{cid}*", recursive=True) if os.path.isdir(p)]
    return min(dirs, key=len) if dirs else None


deadline = time.monotonic() + timeout
result = {"health_attempts": 0}
print("polling", flush=True)
while True:
    if time.monotonic() > deadline:
        result["error"] = f"no 200 on /health within {timeout:.0f} s"
        print(json.dumps(result), flush=True)
        sys.exit(1)
    result["health_attempts"] += 1
    try:
        if get("/health") == 200:
            result["ready_ns"] = time.time_ns()
            break
    except OSError:
        pass
    time.sleep(0.005)

attempts, statuses = 0, []
while time.monotonic() < deadline:
    attempts += 1
    t0 = time.time_ns()
    try:
        status = get("/tasks?limit=20")
    except OSError as exc:
        status = str(exc)
    t1 = time.time_ns()
    statuses.append(status)
    if attempts == 1:
        result["first_request_ms"] = (t1 - t0) / 1e6
        result["first_request_status"] = status
    if status == 200:
        result["first_query_ns"] = t1
        break
    time.sleep(0.005)
result["query_attempts"] = attempts
if len(statuses) > 1:
    result["query_statuses"] = statuses[:10]

cgroup = cgroup_of(container_id)
time.sleep(max(0.0, (result["ready_ns"] + 5_000_000_000 - time.time_ns()) / 1e9))
if cgroup:
    with open(os.path.join(cgroup, "memory.current")) as f:
        result["memory_idle_bytes"] = int(f.read())
print(json.dumps(result), flush=True)
