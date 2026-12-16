"""Wait for the first 200 on a path, /health by default. usage: wait.py <host> <port> <timeout_s> [<path>]"""
import http.client
import sys
import time

host, port, timeout = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
path = sys.argv[4] if len(sys.argv) > 4 else "/health"
deadline = time.monotonic() + timeout
while time.monotonic() < deadline:
    try:
        conn = http.client.HTTPConnection(host, port, timeout=2)
        conn.request("GET", path)
        if conn.getresponse().status == 200:
            sys.exit(0)
    except OSError:
        pass
    time.sleep(0.1)
print(f"no 200 on {path} after {timeout:.0f} s", file=sys.stderr)
sys.exit(1)
