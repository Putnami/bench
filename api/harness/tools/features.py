"""Feature probes of api/SPEC.md ("Feature probes"). Prints one JSON object.

usage: features.py requests <host> <port>   20 requests that succeed: their status and request id headers
       features.py probes <host> <port>     the probes of the protections
       features.py report <dir>             the features of one cell, from the files features.sh wrote in <dir>:
                                            requests.json, request-log.txt, probes.json and, when the profile
                                            pushes telemetry, otlp.json
       features.py <host> <port>            requests and probes, then their features, without the request log and
                                            the telemetry, which the service's output shows
Each probe is one request, or one connection for the request deadline. Each feature of KPIS.md is present when
every probe it depends on gives the answer the spec expects.
"""
import json
import os
import re
import socket
import sys
import time

MODES = ("requests", "probes", "report")
mode = sys.argv[1] if sys.argv[1] in MODES else "all"
if mode in ("requests", "probes"):
    host, port = sys.argv[2], int(sys.argv[3])
elif mode == "all":
    host, port = sys.argv[1], int(sys.argv[2])
else:
    host, port = "", 0
SELF = f"http://{host}:{port}"
FOREIGN = "https://evil.example"
HEADERS = ("allow", "content-type", "content-security-policy", "x-content-type-options", "content-length")
# Headers that carry a request's id or its trace back to the client.
REQUEST_ID_HEADERS = ("x-request-id", "request-id", "x-correlation-id", "traceparent", "traceresponse", "x-trace-id",
                      "x-cloud-trace-context", "x-amzn-trace-id")
REQUESTS = 20
# A stack frame: "at f (file:line:column)" within one JSON string, a TypeScript or Go file and line, a
# goroutine dump or a Python traceback. A frame never spans a quote, so "at position 1" in a parse message
# followed by "statusCode":400 is not one.
STACK = re.compile(r"(\bat [^\"\n]*:\d+:\d+|\.ts:\d+|\.go:\d+|goroutine \d+|Traceback|\bstack\b)", re.I)


def exchange(method, path, body=b"", headers=None, read_timeout=10.0):
    """Sends one request on a fresh connection, returns (status, headers, body)."""
    head = [f"{method} {path} HTTP/1.1", f"Host: {host}:{port}", "Connection: close"]
    for k, v in (headers or {}).items():
        head.append(f"{k}: {v}")
    if body or method in ("POST", "PUT", "PATCH"):
        head.append(f"Content-Length: {len(body)}")
    raw = ("\r\n".join(head) + "\r\n\r\n").encode() + body
    s = socket.create_connection((host, port), timeout=read_timeout)
    try:
        try:
            s.sendall(raw)
        except OSError:
            pass  # the server may answer and close before reading a large body
        data = b""
        while True:
            try:
                chunk = s.recv(65536)
            except OSError:
                break
            if not chunk:
                break
            data += chunk
            if method == "HEAD" and b"\r\n\r\n" in data:
                break
    finally:
        s.close()
    return parse(data)


def parse(data):
    if not data:
        return None, {}, b""
    head, _, body = data.partition(b"\r\n\r\n")
    lines = head.decode("latin-1").split("\r\n")
    status = int(lines[0].split()[1])
    hdrs = {}
    for line in lines[1:]:
        k, _, v = line.partition(":")
        hdrs[k.strip().lower()] = v.strip()
    if hdrs.get("transfer-encoding", "").lower() == "chunked":
        body = dechunk(body)
    return status, hdrs, body


def dechunk(body):
    out = b""
    while body:
        size_line, _, rest = body.partition(b"\r\n")
        try:
            size = int(size_line.split(b";")[0], 16)
        except ValueError:
            break
        if size == 0:
            break
        out += rest[:size]
        body = rest[size + 2:]
    return out


def slow_body():
    """POST /tasks with a 100-byte body sent one byte every 5 s. Returns (status, seconds)."""
    body = b'{"title":"' + b"x" * 88 + b'"}'
    head = (f"POST /tasks HTTP/1.1\r\nHost: {host}:{port}\r\nContent-Type: application/json\r\n"
            f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n").encode()
    s = socket.create_connection((host, port), timeout=1)
    t0 = time.monotonic()
    s.sendall(head)
    data, sent = b"", 0
    while time.monotonic() - t0 < 40:
        try:
            chunk = s.recv(65536)
            if not chunk:
                break
            data += chunk
            if b"\r\n\r\n" in data:
                break
        except socket.timeout:
            pass
        except OSError:
            break
        if sent < len(body) and time.monotonic() - t0 >= 5 * (sent + 1):
            try:
                s.sendall(body[sent:sent + 1])
                sent += 1
            except OSError:
                break
    elapsed = time.monotonic() - t0
    s.close()
    status = parse(data)[0] if data else None
    return status, round(elapsed, 1), sent


def probe(name, method, path, body=b"", headers=None):
    status, hdrs, data = exchange(method, path, body, headers)
    return {"probe": name, "status": status, "headers": {k: hdrs[k] for k in HEADERS if k in hdrs},
            "body": data[:200].decode("utf-8", "replace")}


JSON = {"Content-Type": "application/json"}


def requests():
    """REQUESTS answers of GET /tasks?limit=1, each on its own connection: their status and request id headers."""
    answers = []
    for _ in range(REQUESTS):
        status, hdrs, _ = exchange("GET", "/tasks?limit=1")
        answers.append({"status": status, "headers": {k: hdrs[k] for k in REQUEST_ID_HEADERS if k in hdrs}})
    return {"path": "/tasks?limit=1", "answers": answers}


def probes():
    """The probes of the protections: one answer each, then the request deadline."""
    created = exchange("POST", "/tasks", b'{"title":"features"}', JSON)
    task_id = json.loads(created[2])["id"] if created[0] == 201 else "00000000-0000-4000-8000-000000000001"
    big = b'{"title":"' + b"a" * 1_100_000 + b'"}'
    p = {}
    for item in [
        probe("GET /health", "GET", "/health"),
        probe("POST /tasks", "POST", "/tasks", b'{"title":"x"}', JSON),
        probe("POST /tasks bad JSON", "POST", "/tasks", b"{", JSON),
        probe("POST /tasks empty title", "POST", "/tasks", b'{"title":""}', JSON),
        probe("POST /tasks 1.1 MB", "POST", "/tasks", big, JSON),
        probe("POST /tasks cross-site", "POST", "/tasks", b'{"title":"x"}', {**JSON, "Sec-Fetch-Site": "cross-site", "Origin": FOREIGN}),
        probe("POST /tasks foreign Origin", "POST", "/tasks", b'{"title":"x"}', {**JSON, "Origin": FOREIGN}),
        probe("POST /tasks own Origin", "POST", "/tasks", b'{"title":"x"}', {**JSON, "Origin": SELF}),
        probe("PATCH foreign Origin", "PATCH", f"/tasks/{task_id}", b'{"done":true}', {**JSON, "Origin": FOREIGN}),
        probe("DELETE foreign Origin", "DELETE", f"/tasks/{task_id}", b"", {"Origin": FOREIGN}),
        probe("GET /tasks/{unknown}", "GET", "/tasks/00000000-0000-4000-8000-000000000000"),
        probe("GET /tasks/nope", "GET", "/tasks/nope"),
        probe("GET /tasks?limit=0", "GET", "/tasks?limit=0"),
        probe("HEAD /health", "HEAD", "/health"),
        probe("OPTIONS /tasks", "OPTIONS", "/tasks"),
        probe("PUT /tasks", "PUT", "/tasks", b"{}", JSON),
        probe("GET /nope", "GET", "/nope"),
    ]:
        p[item["probe"]] = item
    status, seconds, sent = slow_body()
    p["POST /tasks slow body"] = {"probe": "POST /tasks slow body", "status": status, "seconds": seconds, "bytes_sent": sent}
    return list(p.values())


def json_object(line):
    try:
        return isinstance(json.loads(line), dict)
    except ValueError:
        return False


def report(directory):
    """The features of one cell (KPIS.md), from the files of features.sh."""
    def load(name):
        path = os.path.join(directory, name)
        return json.load(open(path)) if os.path.exists(path) else None

    lines = open(os.path.join(directory, "request-log.txt")).read().splitlines()
    return features_of(load("probes.json"), load("requests.json"), lines, load("otlp.json") or {})


def features_of(probe_list, reqs, log, otlp):
    """The features of KPIS.md: the probes, the requests, the lines the service wrote while it answered the
    requests (None when unread), and the counts of the OTLP collector."""
    p = {x["probe"]: x for x in probe_list}
    lines = [line for line in (log or []) if line.strip()]

    def st(name):
        return p[name]["status"]

    def hdr(name, key):
        return p[name].get("headers", {}).get(key, "")

    def secure(name):
        return (hdr(name, "x-content-type-options").lower() == "nosniff"
                and "frame-ancestors 'none'" in hdr(name, "content-security-policy"))

    def json_400(name):
        return st(name) == 400 and "json" in hdr(name, "content-type") and not STACK.search(p[name]["body"])

    slow = p["POST /tasks slow body"]
    answers = reqs["answers"]
    ok = [a for a in answers if a["status"] == 200]
    # A request id: one of REQUEST_ID_HEADERS on every answer, with a value of its own on each.
    id_headers = [h for h in REQUEST_ID_HEADERS
                  if len(ok) == len(answers) and all(h in a["headers"] for a in ok)
                  and len({a["headers"][h] for a in ok}) == len(ok)]
    # A request log: one JSON line or more per request, in the lines the service wrote while it answered them.
    json_lines = [line for line in lines if json_object(line)]
    signals = {path.rsplit("/", 1)[-1]: c for path, c in otlp.items()}
    features = {
        "security_headers": secure("GET /health") and secure("POST /tasks"),
        "origin_check": all(st(n) == 403 for n in ("POST /tasks cross-site", "POST /tasks foreign Origin",
                                                      "PATCH foreign Origin", "DELETE foreign Origin"))
                        and st("POST /tasks own Origin") == 201,
        "body_limit": st("POST /tasks 1.1 MB") == 413,
        "request_deadline": slow["status"] == 408 and slow["seconds"] <= 35,
        "method_handling": st("HEAD /health") == 200 and p["HEAD /health"]["body"] == ""
                           and st("OPTIONS /tasks") in (200, 204) and hdr("OPTIONS /tasks", "allow") != ""
                           and st("PUT /tasks") == 405 and hdr("PUT /tasks", "allow") != "",
        "validation_errors": json_400("POST /tasks bad JSON") and st("POST /tasks empty title") == 400
                             and st("GET /tasks/nope") == 400 and st("GET /tasks?limit=0") == 400,
        "request_id": bool(id_headers),
        "request_log": len(json_lines) >= len(answers),
        "telemetry": any(signals.get(s, {}).get("items", 0) > 0 for s in ("metrics", "traces")),
    }
    routing = {"unknown id 404": st("GET /tasks/{unknown}") == 404, "unknown path 404": st("GET /nope") == 404}
    if log is None:
        del features["request_log"], features["telemetry"]
    operability = {"requests": len(answers), "answered_200": len(ok), "request_id_headers": id_headers,
                   "log_lines": len(lines), "json_log_lines": len(json_lines), "otlp": signals}
    return {"features": {k: "present" if v else "absent" for k, v in features.items()},
            "routing": routing, "operability": operability}


if mode == "requests":
    print(json.dumps(requests(), indent=1))
elif mode == "probes":
    print(json.dumps(probes(), indent=1))
elif mode == "report":
    print(json.dumps(report(sys.argv[2]), indent=1))
else:
    r = requests()
    p = probes()
    print(json.dumps({**features_of(p, r, None, {}), "probes": p}, indent=1))
