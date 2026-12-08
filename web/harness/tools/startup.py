"""Start-up poller. Runs before the service container starts, on the probe cores.

usage: startup.py <host> <port> <service container id> <timeout_s> <first page path>
Prints "polling" once it polls, then polls GET /health every 5 ms until a 200. It then sends the
first real request (GET of the first page, with a browser User-Agent), retried every 5 ms until a 200, and reads the service's
current memory 5 s after ready (cgroup.py). Prints one JSON line; times are CLOCK_REALTIME nanoseconds, the
clock of Docker's events.
"""
import http.client
import json
import os
import sys
import time

import cgroup

host, port, container_id, timeout, page = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]), sys.argv[5]
UA = os.environ["UA"]


def get(path):
    conn = http.client.HTTPConnection(host, port, timeout=2)
    try:
        conn.request("GET", path, headers={"User-Agent": UA})
        resp = conn.getresponse()
        resp.read()
        return resp.status
    finally:
        conn.close()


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
        status = get(page)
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

service = cgroup.of_container(container_id)
time.sleep(max(0.0, (result["ready_ns"] + 5_000_000_000 - time.time_ns()) / 1e9))
if service:
    result["memory_idle_bytes"] = service.memory_current()
print(json.dumps(result), flush=True)
