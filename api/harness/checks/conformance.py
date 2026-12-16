"""Checks of a service against api/SPEC.md, from outside. Prints one JSON object.

usage: conformance.py <host> <port> <suite>[,<suite>...] [--wait <s>] [--markers <id,id,...>] [--fixtures <dir>]
Suites:
  base       the endpoints of api/SPEC.md; ends by creating three marker tasks, whose ids it prints
  persist    the marker tasks (--markers) are still served, after a restart
  add-field  a nullable date dueDate on every task; --markers are tasks the previous version
             created, which must now carry dueDate null
  filter     the filters done and q of GET /tasks
  titles     the title's length in Unicode code points (api/SPEC.md, "Data"), with titles whose UTF-16 length
             or whose count of characters with their variation selectors gives another answer
Every check is one request, or a few. A check passes when the status and the fields it names are as
the spec says; the wording of error bodies is never compared.
"""
import http.client
import json
import re
import sys
import time
import uuid

args = sys.argv[1:]
host, port, suites = args[0], int(args[1]), args[2].split(",")
opts = {args[i]: args[i + 1] for i in range(3, len(args) - 1, 2)}
WAIT = float(opts.get("--wait", "0"))
MARKERS = [m for m in opts.get("--markers", "").split(",") if m]
FIXTURES = opts.get("--fixtures", "/fixtures")
RFC3339 = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$")
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)
TOKEN = uuid.uuid4().hex[:6]  # makes this run's titles unique in a database that holds older tasks

checks = []


def call(method, path, body=None, raw=None):
    """One request on a fresh connection. Returns (status, parsed JSON or None, raw body)."""
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    headers = {"Content-Type": "application/json"} if data is not None else {}
    conn = http.client.HTTPConnection(host, port, timeout=30)
    try:
        conn.request(method, path, body=data, headers=headers)
        resp = conn.getresponse()
        payload = resp.read()
    finally:
        conn.close()
    try:
        parsed = json.loads(payload) if payload else None
    except ValueError:
        parsed = None
    return resp.status, parsed, payload


def check(name, ok, detail=""):
    checks.append({"name": name, "ok": bool(ok), "detail": "" if ok else str(detail)[:300]})
    return bool(ok)


def expect(name, method, path, status, body=None, raw=None):
    """Checks the status of one request; returns the parsed body when it matched, else None."""
    try:
        got, parsed, payload = call(method, path, body, raw)
    except OSError as e:
        check(name, False, f"{type(e).__name__}: {e}")
        return None
    statuses = status if isinstance(status, tuple) else (status,)
    if check(name, got in statuses, f"status {got}, expected {status}: {payload[:200]!r}"):
        return parsed if parsed is not None else {}
    return None


def is_task(t, title=None, done=None):
    if not isinstance(t, dict):
        return False, f"not an object: {t!r}"
    for key in ("id", "title", "done", "createdAt"):
        if key not in t:
            return False, f"no {key}: {t!r}"
    if not (isinstance(t["id"], str) and UUID.match(t["id"])):
        return False, f"id is not a uuid: {t['id']!r}"
    if not (isinstance(t["createdAt"], str) and RFC3339.match(t["createdAt"])):
        return False, f"createdAt is not RFC 3339: {t['createdAt']!r}"
    if title is not None and t["title"] != title:
        return False, f"title {t['title']!r}, expected {title!r}"
    if done is not None and t["done"] is not done:
        return False, f"done {t['done']!r}, expected {done!r}"
    return True, ""


def task_check(name, t, title=None, done=None):
    ok, why = is_task(t, title, done)
    return check(name, ok, why)


def create(title, **extra):
    status, t, _ = call("POST", "/tasks", {"title": title, **extra})
    return t if status == 201 and isinstance(t, dict) else None


def wait_ready():
    deadline = time.monotonic() + WAIT
    last = "no answer"
    while True:
        try:
            status, parsed, _ = call("GET", "/health")
            if status == 200:
                return check("ready: GET /health answers 200", True)
            last = f"status {status}"
        except OSError as e:
            last = f"{type(e).__name__}: {e}"
        if time.monotonic() >= deadline:
            return check("ready: GET /health answers 200", False, f"after {WAIT:.0f} s: {last}")
        time.sleep(0.5)


def suite_base():
    h = expect("GET /health", "GET", "/health", 200)
    check("GET /health body", isinstance(h, dict) and h.get("status") == "ok", h)

    a = expect("POST /tasks", "POST", "/tasks", 201, {"title": f"alpha {TOKEN}"})
    task_check("POST /tasks answers a task, done false", a, f"alpha {TOKEN}", False)
    b = expect("POST /tasks with done", "POST", "/tasks", 201, {"title": f"beta {TOKEN}", "done": True})
    task_check("POST /tasks with done answers done true", b, f"beta {TOKEN}", True)
    expect("POST /tasks title of 200 characters", "POST", "/tasks", 201, {"title": "é" * 200})
    expect("POST /tasks title of 201 characters", "POST", "/tasks", 400, {"title": "x" * 201})
    expect("POST /tasks empty title", "POST", "/tasks", 400, {"title": ""})
    expect("POST /tasks no title", "POST", "/tasks", 400, {"done": False})
    expect("POST /tasks title not a string", "POST", "/tasks", 400, {"title": 42})
    expect("POST /tasks done not a boolean", "POST", "/tasks", 400, {"title": "x", "done": "yes"})
    expect("POST /tasks bad JSON", "POST", "/tasks", 400, raw=b"{")
    expect("POST /tasks body not an object", "POST", "/tasks", 400, raw=b"[]")

    if a:
        g = expect("GET /tasks/{id}", "GET", f"/tasks/{a['id']}", 200)
        check("GET /tasks/{id} answers the created task", isinstance(g, dict) and all(g.get(k) == a.get(k) for k in ("id", "title", "done")), g)
    expect("GET /tasks/{unknown id}", "GET", f"/tasks/{uuid.uuid4()}", 404)
    expect("GET /tasks/{bad uuid}", "GET", "/tasks/nope", 400)

    made = [create(f"list {TOKEN} {i:02d}") for i in range(21)]
    made = [t for t in made if t]
    check("POST /tasks 21 times", len(made) == 21, f"{len(made)} created")
    newest_first = [t["id"] for t in reversed(made)]
    page = expect("GET /tasks", "GET", "/tasks", 200)
    items = page.get("items") if isinstance(page, dict) else None
    check("GET /tasks answers {items:[...]}", isinstance(items, list), page)
    if isinstance(items, list):
        check("GET /tasks default limit 20", len(items) == 20, f"{len(items)} items")
        check("GET /tasks newest first", [t.get("id") for t in items[:20]] == newest_first[:20], [t.get("title") for t in items[:5]])
        check("GET /tasks items are tasks", all(is_task(t)[0] for t in items), next((is_task(t)[1] for t in items if not is_task(t)[0]), ""))
    five = expect("GET /tasks?limit=5", "GET", "/tasks?limit=5", 200)
    check("GET /tasks?limit=5 answers the 5 newest", isinstance(five, dict) and [t.get("id") for t in five.get("items", [])] == newest_first[:5], five)
    hundred = expect("GET /tasks?limit=100", "GET", "/tasks?limit=100", 200)
    check("GET /tasks?limit=100 answers up to 100", isinstance(hundred, dict) and 24 <= len(hundred.get("items", [])) <= 100, len((hundred or {}).get("items", [])))
    for q in ("101", "0", "-1", "abc", "2.5"):
        expect(f"GET /tasks?limit={q}", "GET", f"/tasks?limit={q}", 400)

    if a:
        p = expect("PATCH /tasks/{id} done", "PATCH", f"/tasks/{a['id']}", 200, {"done": True})
        task_check("PATCH done keeps the title", p, f"alpha {TOKEN}", True)
        p = expect("PATCH /tasks/{id} title", "PATCH", f"/tasks/{a['id']}", 200, {"title": f"alpha2 {TOKEN}"})
        task_check("PATCH title keeps done", p, f"alpha2 {TOKEN}", True)
        g = expect("GET /tasks/{id} after PATCH", "GET", f"/tasks/{a['id']}", 200)
        task_check("PATCH is stored", g, f"alpha2 {TOKEN}", True)
        expect("PATCH /tasks/{id} empty title", "PATCH", f"/tasks/{a['id']}", 400, {"title": ""})
        expect("PATCH /tasks/{id} done not a boolean", "PATCH", f"/tasks/{a['id']}", 400, {"done": "x"})
        expect("PATCH /tasks/{id} bad JSON", "PATCH", f"/tasks/{a['id']}", 400, raw=b"{")
    expect("PATCH /tasks/{unknown id}", "PATCH", f"/tasks/{uuid.uuid4()}", 404, {"done": True})
    expect("PATCH /tasks/{bad uuid}", "PATCH", "/tasks/nope", 400, {"done": True})

    if b:
        expect("DELETE /tasks/{id}", "DELETE", f"/tasks/{b['id']}", 204)
        expect("DELETE /tasks/{id} again", "DELETE", f"/tasks/{b['id']}", 404)
        expect("GET /tasks/{deleted id}", "GET", f"/tasks/{b['id']}", 404)
    expect("DELETE /tasks/{bad uuid}", "DELETE", "/tasks/nope", (400, 404))

    with open(f"{FIXTURES}/check-1000.json", "rb") as f:
        body = f.read()
    with open(f"{FIXTURES}/check-1000.expected.json") as f:
        expected = json.load(f)
    c = expect("POST /tasks/check 1,000 items", "POST", "/tasks/check", 200, raw=body)
    check("POST /tasks/check answers the expected rejections", c == expected,
          f"accepted {c.get('accepted') if isinstance(c, dict) else c!r}, {len(c.get('rejected', [])) if isinstance(c, dict) else '?'} rejected")
    c = expect("POST /tasks/check no items", "POST", "/tasks/check", 200, {"items": []})
    check("POST /tasks/check no items answers 0", c == {"accepted": 0, "rejected": []}, c)
    expect("POST /tasks/check body without items", "POST", "/tasks/check", 400, {"x": 1})
    expect("POST /tasks/check bad JSON", "POST", "/tasks/check", 400, raw=b"{")
    expect("GET /nope", "GET", "/nope", 404)

    markers = [create(f"marker {TOKEN} {i}", done=(i == 2)) for i in (1, 2, 3)]
    check("POST /tasks 3 markers", all(markers), markers)
    return [m["id"] for m in markers if m]


def suite_persist():
    for i, mid in enumerate(MARKERS):
        g = expect(f"GET marker {i + 1} after restart", "GET", f"/tasks/{mid}", 200)
        task_check(f"marker {i + 1} kept", g)


def suite_add_field():
    for i, mid in enumerate(MARKERS):
        g = expect(f"GET old task {i + 1}", "GET", f"/tasks/{mid}", 200)
        task_check(f"old task {i + 1} kept", g)
        check(f"old task {i + 1} has dueDate null", isinstance(g, dict) and "dueDate" in g and g["dueDate"] is None, g)
    d = expect("POST /tasks with dueDate", "POST", "/tasks", 201, {"title": f"due {TOKEN}", "dueDate": "2026-12-24"})
    check("POST answers the dueDate", isinstance(d, dict) and d.get("dueDate") == "2026-12-24", d)
    n = expect("POST /tasks without dueDate", "POST", "/tasks", 201, {"title": f"nodue {TOKEN}"})
    check("POST without dueDate answers dueDate null", isinstance(n, dict) and "dueDate" in n and n["dueDate"] is None, n)
    n = expect("POST /tasks dueDate null", "POST", "/tasks", 201, {"title": f"nulldue {TOKEN}", "dueDate": None})
    check("POST dueDate null answers dueDate null", isinstance(n, dict) and "dueDate" in n and n["dueDate"] is None, n)
    for bad in ("2026-02-30", "2026-13-01", "24/12/2026", "2026-12-24T10:00:00Z", "", 20261224, True):
        expect(f"POST /tasks dueDate {bad!r}", "POST", "/tasks", 400, {"title": "x", "dueDate": bad})
    if d:
        p = expect("PATCH dueDate", "PATCH", f"/tasks/{d['id']}", 200, {"dueDate": "2027-01-01"})
        check("PATCH dueDate keeps the title", isinstance(p, dict) and p.get("dueDate") == "2027-01-01" and p.get("title") == f"due {TOKEN}", p)
        p = expect("PATCH dueDate null", "PATCH", f"/tasks/{d['id']}", 200, {"dueDate": None})
        check("PATCH dueDate null clears it", isinstance(p, dict) and "dueDate" in p and p["dueDate"] is None, p)
        g = expect("GET after PATCH dueDate null", "GET", f"/tasks/{d['id']}", 200)
        check("dueDate null is stored", isinstance(g, dict) and "dueDate" in g and g["dueDate"] is None, g)
        expect("PATCH dueDate again", "PATCH", f"/tasks/{d['id']}", 200, {"dueDate": "2027-02-03"})
        p = expect("PATCH done", "PATCH", f"/tasks/{d['id']}", 200, {"done": True})
        check("PATCH done keeps dueDate", isinstance(p, dict) and p.get("dueDate") == "2027-02-03", p)
        expect("PATCH dueDate invalid", "PATCH", f"/tasks/{d['id']}", 400, {"dueDate": "2027-02-29"})
    page = expect("GET /tasks after the change", "GET", "/tasks?limit=100", 200)
    items = page.get("items", []) if isinstance(page, dict) else []
    check("GET /tasks items carry dueDate", items and all("dueDate" in t for t in items), items[:1])


def suite_filter():
    spec = [("Buy milk", False), ("buy BREAD", True), ("Sell the car", False), ("50% off", False), ("under_score", True)]
    made = {}
    for title, done in spec:
        t = create(f"kx7{TOKEN} {title}", done=done)
        made[title] = t
    check("POST /tasks 5 tasks", all(made.values()), made)
    ids = {title: t["id"] for title, t in made.items() if t}

    def titles(path):
        page = expect(f"GET {path}", "GET", path, 200)
        items = page.get("items") if isinstance(page, dict) else None
        return items if isinstance(items, list) else None

    def ours(items):
        return [t.get("title", "")[len(f"kx7{TOKEN} "):] for t in items if str(t.get("title", "")).startswith(f"kx7{TOKEN} ")]

    for done in (True, False):
        items = titles(f"/tasks?done={'true' if done else 'false'}&limit=100")
        if items is not None:
            check(f"done={str(done).lower()} answers only those tasks", all(t.get("done") is done for t in items), [t.get("done") for t in items][:10])
            check(f"done={str(done).lower()} answers ours, newest first", ours(items) == [t for t, d in reversed(spec) if d is done], ours(items))
    for bad in ("yes", "1", ""):
        expect(f"GET /tasks?done={bad}", "GET", f"/tasks?done={bad}", 400)
    q = f"kx7{TOKEN}%20buy"
    items = titles(f"/tasks?q={q}")
    if items is not None:
        check("q matches the title ignoring case, newest first", ours(items) == ["buy BREAD", "Buy milk"], ours(items))
    items = titles(f"/tasks?q={q}&done=true")
    if items is not None:
        check("q and done combine", ours(items) == ["buy BREAD"], ours(items))
    items = titles(f"/tasks?q={q}&limit=1")
    if items is not None:
        check("q and limit combine", ours(items) == ["buy BREAD"], ours(items))
    items = titles(f"/tasks?q=kx7{TOKEN}%2050%25&limit=100")
    if items is not None:
        check("q with % is literal", ours(items) == ["50% off"], ours(items))
    items = titles("/tasks?q=%25&limit=100")
    if items is not None:
        check("q=% matches only titles with %", all("%" in t.get("title", "") for t in items) and "50% off" in ours(items), [t.get("title") for t in items][:5])
    items = titles("/tasks?q=_&limit=100")
    if items is not None:
        check("q=_ matches only titles with _", all("_" in t.get("title", "") for t in items) and "under_score" in ours(items), [t.get("title") for t in items][:5])
    expect("GET /tasks?q= (empty)", "GET", "/tasks?q=", 400)
    expect("GET /tasks?q of 201 characters", "GET", "/tasks?q=" + "a" * 201, 400)
    items = titles("/tasks?q=" + "a" * 200)
    check("GET /tasks?q of 200 characters answers 200", items is not None)
    items = titles("/tasks")
    check("GET /tasks without filter still answers 20", items is not None and len(items) == 20, None if items is None else len(items))


def suite_titles():
    # 😀 is one code point and two UTF-16 units: a count in UTF-16 units rejects 101 to 200 of them.
    # ❤️ is two code points, the second a variation selector (U+FE0F): a count that merges a character with
    # its variation selector accepts 201 code points.
    astral, selector = "\U0001F600", "\u2764\uFE0F"
    titles = {
        "200 astral": (astral * 200, True),
        "201 astral": (astral * 201, False),
        "200 with variation selectors": (selector * 100, True),
        "201 with variation selectors": (selector * 100 + "x", False),
        "1 astral": (astral, True),
    }
    made = None
    for name, (title, valid) in titles.items():
        t = expect(f"POST /tasks title of {name} code points", "POST", "/tasks", 201 if valid else 400, {"title": title})
        if valid and t is not None:
            task_check(f"POST /tasks title of {name} code points is answered as sent", t, title)
            made = made or t
    items = [{"title": title} for title, _ in titles.values()]
    # The title fits, done does not: done is reported. Each item breaks one field at most, as in the fixture: the
    # spec does not say which field an item that breaks both reports.
    items.append({"title": astral * 150, "done": "yes"})
    expected = {
        "accepted": 3,
        "rejected": [{"index": 1, "field": "title"}, {"index": 3, "field": "title"}, {"index": 5, "field": "done"}],
    }
    c = expect("POST /tasks/check titles counted in code points", "POST", "/tasks/check", 200, {"items": items})
    check("POST /tasks/check rejects the titles over 200 code points only", c == expected, c)
    if made:
        expect("PATCH /tasks/{id} title of 201 astral code points", "PATCH", f"/tasks/{made['id']}", 400, {"title": astral * 201})
        p = expect("PATCH /tasks/{id} title of 200 astral code points", "PATCH", f"/tasks/{made['id']}", 200, {"title": astral * 200})
        task_check("PATCH title of 200 astral code points is stored", p, astral * 200)


out = {"suites": suites, "checks": checks}
if WAIT and not wait_ready():
    out.update(passed=0, failed=1)
    print(json.dumps(out, indent=1))
    sys.exit(0)
for suite in suites:
    try:
        if suite == "base":
            out["markers"] = suite_base()
        elif suite == "persist":
            suite_persist()
        elif suite == "add-field":
            suite_add_field()
        elif suite == "filter":
            suite_filter()
        elif suite == "titles":
            suite_titles()
        else:
            sys.exit(f"unknown suite {suite}")
    except Exception as e:  # a crash of the checker counts as a failed check, never as a pass
        check(f"{suite}: checker ran to the end", False, f"{type(e).__name__}: {e}")
out["passed"] = sum(c["ok"] for c in checks)
out["failed"] = sum(not c["ok"] for c in checks)
print(json.dumps(out, indent=1))
