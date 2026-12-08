"""Wait for the first 200 on /health. usage: wait.py <host> <port> <timeout_s>"""
import http.client
import sys
import time

host, port, timeout = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
deadline = time.monotonic() + timeout
while time.monotonic() < deadline:
    try:
        conn = http.client.HTTPConnection(host, port, timeout=2)
        conn.request("GET", "/health")
        if conn.getresponse().status == 200:
            sys.exit(0)
    except OSError:
        pass
    time.sleep(0.1)
print(f"no 200 on /health after {timeout:.0f} s", file=sys.stderr)
sys.exit(1)
