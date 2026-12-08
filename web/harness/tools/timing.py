"""Unloaded timing of one page: one client, one connection per request, N requests after a warm-up.

usage: timing.py <url> <out.json> [uid]
Times from sending the request: to the end of the response headers (ttfb), to the first "<h1" of the
body (first_content: a server that holds the body until every Suspense boundary resolves shows it
late; for /health, the body), and to the last byte. WARM requests first (default 20), then N (default
50); medians in ms. With a uid, every request carries the cookie uid=<uid>.
"""
import json
import os
import socket
import statistics
import sys
import time
from urllib.parse import urlparse

url, out = urlparse(sys.argv[1]), sys.argv[2]
uid = sys.argv[3] if len(sys.argv) > 3 else None
WARM, N = int(os.environ.get("WARM", "20")), int(os.environ.get("N", "50"))
UA = os.environ["UA"]
cookie = f"Cookie: uid={uid}\r\n" if uid else ""
request = (f"GET {url.path or '/'} HTTP/1.1\r\nHost: {url.hostname}\r\nUser-Agent: {UA}\r\n{cookie}"
           "Connection: close\r\n\r\n").encode()


def one():
    s = socket.create_connection((url.hostname, url.port or 80))
    t0 = time.perf_counter()
    s.sendall(request)
    buf, th, tc = b"", None, None
    while True:
        b = s.recv(65536)
        if not b:
            break
        buf += b
        t = time.perf_counter() - t0
        if th is None and b"\r\n\r\n" in buf:
            th = t
        if th is not None and tc is None:
            body = buf.split(b"\r\n\r\n", 1)[1]
            if b"<h1" in body or (url.path == "/health" and body):
                tc = t
    end = time.perf_counter() - t0
    s.close()
    head, _, body = buf.partition(b"\r\n\r\n")
    status = int(head.split(b" ", 2)[1]) if head else 0
    return status, th, tc if tc is not None else end, end, len(body)


for _ in range(WARM):
    one()
rows = [one() for _ in range(N)]
statuses = sorted({r[0] for r in rows})
ms = lambda i: round(statistics.median(r[i] for r in rows) * 1000, 3)
report = {"n": N, "statuses": statuses, "ttfb_ms": ms(1), "first_content_ms": ms(2), "last_byte_ms": ms(3),
          "body_bytes": rows[-1][4], "valid": statuses == [200], "invalid": [] if statuses == [200] else [f"statuses {statuses}"]}
with open(out, "w") as f:
    json.dump(report, f, indent=1)
