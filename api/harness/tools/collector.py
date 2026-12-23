"""The bench's OTLP collector (api/SPEC.md, "Ladder"): it takes the OTLP/HTTP pushes of a service, on
/v1/metrics, /v1/traces and /v1/logs, answers each 200 with an empty JSON body, as a collector answers a push it
accepts in full, and keeps only counts: per path, the pushes, their bytes and the items they carry (data points,
spans, log records). GET /counts answers the counts as JSON.

usage: collector.py <port>
It runs on the generator cores: its CPU is not the service's.
"""
import gzip
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

counts, lock = {}, threading.Lock()


def items(path, body):
    """The data points, spans or log records of one OTLP/JSON push; None when the body is not OTLP/JSON."""
    try:
        doc = json.loads(body)
    except ValueError:
        return None
    n = 0
    if path.endswith("/traces"):
        for rs in doc.get("resourceSpans", []):
            for ss in rs.get("scopeSpans", []):
                n += len(ss.get("spans", []))
    elif path.endswith("/logs"):
        for rl in doc.get("resourceLogs", []):
            for sl in rl.get("scopeLogs", []):
                n += len(sl.get("logRecords", []))
    elif path.endswith("/metrics"):
        for rm in doc.get("resourceMetrics", []):
            for sm in rm.get("scopeMetrics", []):
                for m in sm.get("metrics", []):
                    for kind in ("sum", "gauge", "histogram", "exponentialHistogram", "summary"):
                        n += len(m.get(kind, {}).get("dataPoints", []))
    return n


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def read_body(self):
        if self.headers.get("Transfer-Encoding", "").lower() == "chunked":
            body = b""
            while True:
                size = int(self.rfile.readline().split(b";")[0], 16)
                if size == 0:
                    self.rfile.readline()
                    return body
                body += self.rfile.read(size)
                self.rfile.readline()
        return self.rfile.read(int(self.headers.get("Content-Length") or 0))

    def answer(self, status, body):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        body = self.read_body()
        size = len(body)
        if self.headers.get("Content-Encoding", "").lower() == "gzip":
            body = gzip.decompress(body)
        n = items(self.path, body)
        with lock:
            c = counts.setdefault(self.path, {"posts": 0, "bytes": 0, "items": 0, "not_json": 0})
            c["posts"] += 1
            c["bytes"] += size
            if n is None:
                c["not_json"] += 1
            else:
                c["items"] += n
        self.answer(200, b"{}")

    def do_GET(self):
        if self.path != "/counts":
            self.answer(404, b"{}")
            return
        with lock:
            self.answer(200, json.dumps(counts, sort_keys=True).encode())

    def log_message(self, *args):
        pass


ThreadingHTTPServer(("0.0.0.0", int(sys.argv[1])), Handler).serve_forever()
