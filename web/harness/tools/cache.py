"""The cache-behavior scenario (web/SPEC.md, part B): checks of one subject's caches, from outside, on an
unloaded service.

usage: cache.py <base-url> <out.json> [<service container id> [<variant of /isr>...]]
With the container id, publish also reads the service's CPU (its cgroup, mounted at /host/cgroup).
Checks, in this order (each one's method is in its function):
  pages      every page 200 with its markers; HTML, gzip and client JavaScript bytes; the visible text's digest
  headers    Cache-Control, ETag, Vary of each page, and whether a conditional request answers 304
  nonce      on a cache hit, the CSP header allows the nonce the cached HTML carries
  isolation  50 users x 10 requests, 16 at a time, in random order: each answer is its own user's page
  isr        /isr polled every 50 ms for 21 s: age of the content served (now - generatedAt), regenerations
  publish    where a publication rebuilds /tagged and what it costs: 10 publishes read by one reader, then 10
             read by 64 readers at once; the time of the POST and of the first read, and the service's CPU
  miss_hit   30 new users: the first request (cache miss) against the next five (hits), on both user pages
  variants   the isr check on each variant of /isr the subject has (web/SPEC.md, "Variants of a page")
The service and this script share the host's clock, so ages are exact to the millisecond.
"""
import concurrent.futures, gzip, hashlib, html, json, os, random, re, statistics, sys, threading, time, urllib.error, urllib.request

import cgroup

BASE, OUT = sys.argv[1].rstrip("/"), sys.argv[2]
SVC = cgroup.of_container(sys.argv[3]) if len(sys.argv) > 3 else None
VARIANTS = sys.argv[4:]
READERS = 64      # the readers of a burst: the connections of the load at saturation (METHOD.md, section 4)
DATA_WAIT_MS = 20  # fetchRows waits 20 ms (web/SPEC.md, part B): a render of /tagged takes 20 ms at least
UA = os.environ["UA"]
PAGES = {"home": "/", "static": "/static", "isr": "/isr", "tagged": "/tagged",
         "user-cached": "/user/cached", "user-live": "/user/live"}
MARKERS = {"home": ["Hello cache"], "static": ["<h1>Static</h1>", "Item 1000<"], "isr": ["<h1>ISR</h1>", "Item 1000<"],
           "tagged": ["<h1>Tagged</h1>", "Item 1000<"], "user-cached": ["Hello user 7", "User 7 item 100<"],
           "user-live": ["Hello user 7", "User 7 item 100<"]}


def get(path, uid=None, headers=None, method="GET"):
    h = {"User-Agent": UA, **(headers or {})}
    if uid is not None:
        h["Cookie"] = f"uid={uid}"
    req = urllib.request.Request(BASE + path, headers=h, method=method, data=b"" if method == "POST" else None)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read()
            return r.status, {k.lower(): v for k, v in r.headers.items()}, body, (time.perf_counter() - t0) * 1000
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}, e.read(), (time.perf_counter() - t0) * 1000


def clean(doc):
    """The HTML without comments: React separates adjacent text nodes with <!-- -->."""
    return re.sub(r"(?s)<!--.*?-->", "", doc)


def visible(doc):
    doc = re.sub(r"(?is)<(script|style|template|head)\b.*?</\1>", " ", doc)
    doc = re.sub(r"(?s)<!--.*?-->", " ", doc)
    doc = re.sub(r"(?s)<div hidden[^>]*>|<[^>]+>", " ", doc)
    text = re.sub(r"\b\d{13}\b", "<ms>", html.unescape(doc))
    return " ".join(sorted(text.split()))


def scripts(doc):
    found = set(re.findall(r"""<script[^>]*\bsrc=["']([^"']+)["']""", doc))
    for tag in re.findall(r"<link\b[^>]*>", doc):
        if re.search(r"""\brel=["']?modulepreload""", tag):
            m = re.search(r"""\bhref=["']([^"']+)["']""", tag)
            if m:
                found.add(m.group(1))
    for body in re.findall(r"(?is)<script\b[^>]*>(.*?)</script>", doc):
        found.update(re.findall(r"""(?:\bimport\s*\(\s*|\bfrom\s*|\bimport\s+)["'](/[^"']+\.m?js)["']""", body))
    return sorted(found)


def pct(values, p):
    v = sorted(values)
    return round(v[min(len(v) - 1, int(len(v) * p))], 2) if v else None


def pages():
    """Every page twice (the second from the cache): status, markers, sizes, client JavaScript, visible text."""
    out = {}
    for name, path in PAGES.items():
        uid = 7 if name.startswith("user") else None
        get(path, uid)
        status, _, body, _ = get(path, uid)
        doc = clean(body.decode())
        js = sum(len(gzip.compress(get(s)[2], 6)) for s in scripts(doc))
        out[name] = {"status": status, "markers_ok": all(m in doc for m in MARKERS[name]),
                     "html_bytes": len(body), "html_gzip_bytes": len(gzip.compress(body, 6)),
                     "client_js_gzip_bytes": js, "text_sha1": hashlib.sha1(visible(doc).encode()).hexdigest()[:12]}
    return out


def headers():
    """The caching headers of the second answer, and the status of a request that sends its ETag back."""
    out = {}
    for name, path in PAGES.items():
        uid = 7 if name.startswith("user") else None
        get(path, uid)
        _, h, _, _ = get(path, uid)
        row = {k: h.get(k) for k in ("cache-control", "etag", "last-modified", "vary", "x-nextjs-cache")}
        row["conditional_status"] = get(path, uid, {"If-None-Match": h["etag"]})[0] if h.get("etag") else None
        cc = (h.get("cache-control") or "").lower()
        row["shared_cache_may_store"] = bool(re.search(r"\bpublic\b|s-maxage", cc)) and "private" not in cc and "no-store" not in cc
        out[name] = row
    return out


def nonce():
    """A cached page carries the nonce of the render that filled the cache; the browser runs its inline
    scripts only if the CSP header of the answer allows that nonce."""
    out = {}
    for name in ("user-cached", "user-live", "static", "isr", "tagged"):
        uid = 31337 if name.startswith("user") else None
        get(PAGES[name], uid)
        _, h, body, _ = get(PAGES[name], uid)
        csp = h.get("content-security-policy") or ""
        in_html = sorted(set(re.findall(r'nonce="([^"]+)"', body.decode())))
        allowed = re.findall(r"'nonce-([^']+)'", csp)
        out[name] = {"csp": bool(csp), "html_nonces": len(in_html),
                     "header_allows_html_nonces": all(n in allowed for n in in_html) if csp and in_html else None}
    return out


def isolation():
    """50 users, 10 requests each, shuffled, 16 at a time, then a request with no cookie."""
    jobs = [u for u in range(1, 51) for _ in range(10)]
    random.Random(1).shuffle(jobs)
    out = {}
    for name in ("user-cached", "user-live"):
        def one(uid):
            doc = clean(get(PAGES[name], uid)[2].decode())
            seen = set(re.findall(r"Hello user (\d+)", doc)) | set(re.findall(r"User (\d+) item", doc))
            return seen == {str(uid)}
        with concurrent.futures.ThreadPoolExecutor(16) as pool:
            ok = list(pool.map(one, jobs))
        anon = clean(get(PAGES[name])[2].decode())
        out[name] = {"requests": len(jobs), "wrong_user": ok.count(False),
                     "anonymous_sees_guest": "Hello guest" in anon and "Hello user" not in anon}
    return out


def isr(path="/isr"):
    """Poll /isr, or a variant of it, every 50 ms for 21 s (4 periods of 5 s), from the first request the page gets after the
    service starts. The first content served can be the build's: how long it is served is reported apart
    (build_content_served_ms), and the ages after it (steady) show how stale the page gets at most."""
    polls = []  # (seconds since the first poll, generatedAt, age ms, latency ms)
    t0 = time.time()
    while time.time() < t0 + 21:
        _, _, body, ms = get(path)
        now = time.time()
        m = re.search(r'id="generated-at">(\d+)<', body.decode())
        if m:
            polls.append((now - t0, int(m.group(1)), now * 1000 - int(m.group(1)), ms))
        time.sleep(0.05)
    first = polls[0][1]
    built = first < t0 * 1000 - 1000  # the first content was rendered before the first request: at build
    steady = [p for p in polls if p[1] != first] if built else polls
    gens = sorted({p[1] for p in polls})
    return {"polls": len(polls), "generations": len(gens), "first_content_from_build": built,
            "build_content_served_ms": round(max(p[0] for p in polls if p[1] == first) * 1000) if built else 0,
            "build_content_age_s": round(polls[0][2] / 1000, 1) if built else None,
            "steady_age_ms_p50": pct([p[2] for p in steady], .5),
            "steady_age_ms_max": round(max(p[2] for p in steady)) if steady else None,
            "steady_over_5s_share": round(sum(p[2] > 5000 for p in steady) / len(steady), 3) if steady else None,
            "latency_ms_p50": pct([p[3] for p in polls], .5), "latency_ms_max": round(max(p[3] for p in polls), 1)}


def version_of(body):
    m = re.search(r'id="version">(\d+)<', body.decode())
    return int(m.group(1)) if m else None


def read_tagged(n):
    """n GETs of /tagged sent at once (one, without threads): [(ms, version)]."""
    if n == 1:
        _, _, body, ms = get("/tagged")
        return [(ms, version_of(body))]
    barrier = threading.Barrier(n)

    def one(_):
        barrier.wait()
        _, _, body, ms = get("/tagged")
        return ms, version_of(body)
    with concurrent.futures.ThreadPoolExecutor(n) as pool:
        return list(pool.map(one, range(n)))


def quiet():
    """Polls the service's CPU every 100 ms until one poll finds it at rest (under 0.3 ms of CPU), 10 s at most:
    the CPU counter at the start of that poll. At rest, a service uses no CPU but for a spike now and then
    (a garbage collection, a timer), which the median of the rounds leaves out."""
    a, deadline = SVC.usage_usec(), time.perf_counter() + 10
    while True:
        time.sleep(0.1)
        b = SVC.usage_usec()
        if b - a < 300 or time.perf_counter() > deadline:
            return a
        a = b


def cpu_of(action):
    """The service's CPU from the start of action until the service is at rest again, so that a rebuild in the
    background counts: (µs or None without a cgroup, the action's result)."""
    if SVC is None:
        return None, action()
    c0 = quiet()
    result = action()
    return quiet() - c0, result


def publish():
    """Where a publication rebuilds /tagged, and what the rebuild costs. A publication is rare and a read is not:
    the POST is timed, never compared.

    One round: POST /publish, then n readers of /tagged at once, then /tagged requested back to back until it shows
    the new version (30 s at most); the service's CPU runs from the POST until the service is at rest again, so a
    rebuild counts wherever it runs: in the POST, in the first read, or in the background after a stale answer.
    10 rounds with one reader, then 10 with 64. The rebuild's CPU is a round's CPU less the CPU of the same reads
    served from the cache (10 rounds of reads alone, median). The burst's CPU over one rebuild's CPU gives the
    rebuild equivalents of 64 readers: about 1 when the framework renders once for all of them. It is a ratio of
    CPU, not a count: readers that wait for a rebuild can cost less than cache hits, so it can be under 1.
    Paid by: the first reader gets a stale page, background; a fresh page after the data wait (20 ms), the first
    read; a fresh page sooner, after a POST of 20 ms or more, the POST."""
    get("/tagged")

    def round_of(n):
        def act():
            status, _, body, post_ms = get("/publish", method="POST",
                                           headers={"Origin": BASE, "Content-Type": "application/json"})
            if status != 200:
                return {"error": f"POST /publish answered {status}: {body[:200]!r}"}
            version, t0 = json.loads(body)["version"], time.perf_counter()
            reads = read_tagged(n)
            fresh = [v is not None and v >= version for _, v in reads]
            stale = 0
            while not any(fresh) and time.perf_counter() - t0 < 30:
                v = version_of(get("/tagged")[2])
                if v is not None and v >= version:
                    break
                stale += 1
            return {"post_ms": round(post_ms, 2), "first_ms": round(reads[0][0], 2), "first_fresh": fresh[0],
                    "fresh_reads": sum(fresh), "read_ms": [round(ms, 2) for ms, _ in reads], "stale_after": stale}
        cpu, r = cpu_of(act)
        if "error" not in r:
            r["cpu_us"] = round(cpu) if cpu is not None else None
            r["paid_by"] = ("background" if not r["first_fresh"] else "first-get" if r["first_ms"] >= DATA_WAIT_MS
                            else "post" if r["post_ms"] >= DATA_WAIT_MS else "unknown")
        time.sleep(0.5)
        return r

    single = [round_of(1) for _ in range(10)]
    burst = [round_of(READERS) for _ in range(10)]
    for r in single + burst:
        if "error" in r:
            return {"error": r["error"]}
    hits = {n: [cpu_of(lambda: read_tagged(n))[0] for _ in range(10)] for n in (1, READERS)}
    med = lambda v: statistics.median(v) if v and None not in v else None
    rebuild = med([r["cpu_us"] for r in single])
    rebuild = rebuild - med(hits[1]) if rebuild is not None else None
    burst_cpu = med([r["cpu_us"] for r in burst])
    burst_cpu = burst_cpu - med(hits[READERS]) if burst_cpu is not None else None
    paid = [r["paid_by"] for r in single]
    burst_ms = [ms for r in burst for ms in r["read_ms"]]
    return {"single": single, "burst": burst, "hit_cpu_us": hits,
            "paid_by": max(set(paid), key=paid.count),
            "post_ms_p50": pct([r["post_ms"] for r in single], .5),
            "first_get_ms_p50": pct([r["first_ms"] for r in single], .5),
            "first_request_fresh": sum(r["first_fresh"] for r in single),
            "rebuild_cpu_us": round(rebuild) if rebuild is not None else None,
            "burst_cpu_us": round(burst_cpu) if burst_cpu is not None else None,
            "rebuild_equivalents": round(burst_cpu / rebuild, 2) if rebuild and burst_cpu is not None and rebuild > 0 else None,
            "burst_ms_p50": pct(burst_ms, .5), "burst_ms_max": round(max(burst_ms), 2),
            "burst_fresh_p50": pct([r["fresh_reads"] for r in burst], .5)}


def miss_hit():
    """30 users never seen: one request each (miss), then five (hits); medians in ms."""
    out = {}
    for name, base_uid in (("user-cached", 5000), ("user-live", 6000)):
        miss, hit = [], []
        for uid in range(base_uid, base_uid + 30):
            miss.append(get(PAGES[name], uid)[3])
            hit.extend(get(PAGES[name], uid)[3] for _ in range(5))
        out[name] = {"miss_ms_p50": pct(miss, .5), "hit_ms_p50": pct(hit, .5), "hit_ms_p90": pct(hit, .9)}
    return out


result = {}
for check in (isr, pages, headers, nonce, isolation, publish, miss_hit):
    result[check.__name__] = check()
if VARIANTS:
    result["isr_variants"] = {path: isr(path) for path in VARIANTS}
json.dump(result, open(OUT, "w"), indent=1)
print(f"cache-behavior -> {OUT}", file=sys.stderr)
