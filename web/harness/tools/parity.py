"""Parity check (web/SPEC.md): every page answers with the visible text the spec gives it.

usage: parity.py <part> <base-url> <out.json> [<variant path>...]
A variant of a page (web/SPEC.md, "Variants of a page"), such as /isr/short, has the text of its page, /isr.
Visible text: the HTML with <script>, <style>, <template> and <head> removed, comments and hidden
<div>s removed, every tag removed, the Suspense fallback ("Loading") dropped, whitespace collapsed,
and compared as a sorted list of words: React moves streamed segments to the end of the document.
Part B masks what changes by design: the render time of /isr and the content version of /tagged.
Also checks the status 404 of an unknown path (and of /table/0 and /table/5001), /health's body, and records
each page's HTML bytes and the scripts it loads (script src, modulepreload, inline module imports).
Probe (report only, it never fails the check): each page's response headers but Date, the Content-Encoding it
answers to a browser's Accept-Encoding, the scripts sent compressed although the request asks for no encoding (their
size is measured decoded), the pages that send a security header, the status of HEAD / and OPTIONS /, and the number
of requests sent, so parity.sh can count log lines per request.
"""
import gzip
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

part, base, out = sys.argv[1], sys.argv[2].rstrip("/"), sys.argv[3]
UA = os.environ["UA"]


def rows(count, prefix):
    return " ".join(f"{i} {prefix} {i} {i * 1.5:.2f}" for i in range(1, count + 1))


def layout(page):
    nav = "Home Table Nested" if part == "render" else "Home Static User"
    return f"SSR bench {nav} {page} Rendered on the server"


def level(n, inner):
    return f"Level {n} " + " ".join(f"Link {i}" for i in range(1, 6)) + f" {inner}"


TABLE = lambda n: f"Table {n} Id Name Price {rows(n, 'Item')}"
USER = lambda uid: f"Hello user {uid} Clicked 0 Id Name Price {rows(100, f'User {uid} item')}"
PAGES = {
    "render": {
        "/": layout("Hello SSR This page is rendered on the server for each request."),
        "/table/100": layout(TABLE(100)),
        "/table/1000": layout(TABLE(1000)),
        "/nested/a/b/c": layout(level(1, level(2, level(3, "Nested")))),
        "/stream": layout("Stream " + " ".join(f"Entry {i}" for i in range(1, 51))),
    },
    "cache": {
        "/": layout("Hello cache The pages of the cache bench."),
        "/static": layout(f"Static Clicked 0 Id Name Price {rows(1000, 'Item')}"),
        "/isr": layout(f"ISR Generated at <ms> Clicked 0 Id Name Price {rows(1000, 'Item')}"),
        "/tagged": layout(f"Tagged Content version <n> Clicked 0 Id Name Price {rows(1000, 'Item')}"),
        "/user/cached": layout(USER(7)),
        "/user/live": layout(USER(7)),
        # A guest has no rows: the page shows no table, or an empty one (its head only).
        "/user/cached#guest": (layout("Hello guest Clicked 0"), layout("Hello guest Clicked 0 Id Name Price")),
        "/user/live#guest": (layout("Hello guest Clicked 0"), layout("Hello guest Clicked 0 Id Name Price")),
    },
}[part]
for variant in sys.argv[4:]:
    PAGES[variant] = PAGES[variant.rsplit("/", 1)[0]]
NOT_FOUND = {"render": ["/missing", "/table/0", "/table/5001"], "cache": ["/missing"]}[part]


BROWSER_ENCODING = "gzip, deflate, br, zstd"  # what Chromium sends
REQUESTS = 0


def get(path, uid=None, encoding=None, with_headers=False):
    """Returns (status, body), or (status, body, headers) with with_headers. urllib sends no Accept-Encoding."""
    global REQUESTS
    REQUESTS += 1
    headers = {"User-Agent": UA}
    if uid:
        headers["Cookie"] = f"uid={uid}"
    if encoding:
        headers["Accept-Encoding"] = encoding
    try:
        with urllib.request.urlopen(urllib.request.Request(base + path, headers=headers), timeout=60) as r:
            status, body, h = r.status, r.read(), r.headers
    except urllib.error.HTTPError as e:
        status, body, h = e.code, e.read(), e.headers
    if not with_headers:
        return status, body
    names = sorted({k.lower() for k in h.keys()} - {"date"})
    return status, body, {n: " | ".join(h.get_all(n)) for n in names}


def method_status(method, path):
    """The status a HEAD or an OPTIONS request gets, and its Allow header."""
    global REQUESTS
    REQUESTS += 1
    req = urllib.request.Request(base + path, headers={"User-Agent": UA}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return {"status": r.status, "allow": r.headers.get("allow")}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "allow": e.headers.get("allow")}


SECURITY_HEADERS = ("content-security-policy", "x-frame-options", "x-content-type-options", "strict-transport-security",
                    "referrer-policy", "cross-origin-opener-policy")


def visible(doc):
    doc = re.sub(r"(?is)<(script|style|template|head)\b.*?</\1>", " ", doc)
    doc = re.sub(r"(?s)<!--.*?-->", " ", doc)
    doc = re.sub(r"(?s)<div hidden[^>]*>|<[^>]+>", " ", doc)
    text = " ".join(html.unescape(doc).replace("Loading", " ").split())
    text = re.sub(r"Generated at \d{13}\b", "Generated at <ms>", text)
    return re.sub(r"Content version \d+\b", "Content version <n>", text)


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


result = {"part": part, "pages": {}, "ok": True}
status, body = get("/health")
result["pages"]["/health"] = {"status": status, "body": body[:20].decode(errors="replace")}
if status != 200 or body.strip() != b"ok":
    result["ok"] = False
for key, expected in PAGES.items():
    expected = expected if isinstance(expected, tuple) else (expected,)
    path, _, guest = key.partition("#")
    t0 = time.monotonic()
    uid = None if guest or not path.startswith("/user") else "7"
    get(path, uid)  # a cache page answers the second request from its cache
    status, body, headers = get(path, uid, with_headers=True)
    encoding = get(path, uid, BROWSER_ENCODING, with_headers=True)[2].get("content-encoding")
    doc = body.decode(errors="replace")
    text = visible(doc)
    js = [s for s in scripts(doc)]
    js_bytes, unasked = 0, {}
    for s in (s for s in js if s.startswith("/")):
        _, js_body, js_headers = get(s, with_headers=True)
        if js_headers.get("content-encoding") == "gzip":  # sent compressed to a request without Accept-Encoding
            unasked[s] = "gzip"
            js_body = gzip.decompress(js_body)
        elif js_headers.get("content-encoding") not in (None, "identity"):
            unasked[s] = js_headers["content-encoding"]
        js_bytes += len(gzip.compress(js_body, 6))
    page = {"status": status, "html_bytes": len(body), "html_gzip_bytes": len(gzip.compress(body, 6)),
            "scripts": len(js), "client_js_gzip_bytes": js_bytes,
            "text_ok": any(sorted(text.split()) == sorted(e.split()) for e in expected),
            "headers": headers, "encoding": encoding, "scripts_encoded_unasked": unasked,
            "seconds": round(time.monotonic() - t0, 2)}
    if not page["text_ok"]:
        got, want = sorted(text.split()), sorted(expected[0].split())
        page["extra_words"] = sorted(set(got) - set(want))[:30]
        page["missing_words"] = sorted(set(want) - set(got))[:30]
        page["text"] = text[:600]
    if status != 200 or not page["text_ok"]:
        result["ok"] = False
    result["pages"][key] = page
for path in NOT_FOUND:
    status, body = get(path)
    ok = status == 404
    result["pages"][path] = {"status": status, "not_found_ok": ok, "says_not_found": "Not found" in visible(body.decode(errors="replace"))}
    if not ok:
        result["ok"] = False
probed = {k: v for k, v in result["pages"].items() if "headers" in v}
result["probe"] = {
    "etag": sorted(k for k, v in probed.items() if "etag" in v["headers"]),
    "x_powered_by": sorted(k for k, v in probed.items() if "x-powered-by" in v["headers"]),
    "set_cookie": sorted(k for k, v in probed.items() if "set-cookie" in v["headers"]),
    "security_headers": sorted(k for k, v in probed.items() if any(h in v["headers"] for h in SECURITY_HEADERS)),
    "head": method_status("HEAD", "/"),
    "options": method_status("OPTIONS", "/"),
    "compressed": {k: v["encoding"] for k, v in sorted(probed.items()) if v["encoding"] not in (None, "identity")},
    # Scripts sent with a Content-Encoding to a request that sends no Accept-Encoding.
    "scripts_encoded_unasked": sorted({u for v in probed.values() for u in v["scripts_encoded_unasked"]}),
}
result["requests"] = REQUESTS
with open(out, "w") as f:
    json.dump(result, f, indent=1)
probe = result["probe"]
print("probe: " + ", ".join(f"{k} {len(probe[k])}/{len(probed)} pages" for k in ("etag", "x_powered_by", "set_cookie", "security_headers", "compressed"))
      + f", scripts encoded unasked {len(probe['scripts_encoded_unasked'])}, HEAD {probe['head']['status']},"
      f" OPTIONS {probe['options']['status']}", file=sys.stderr)
bad = [k for k, v in result["pages"].items() if v.get("status") not in (200, 404) or v.get("text_ok") is False or v.get("not_found_ok") is False]
print(("parity ok" if result["ok"] else "PARITY FAILED: " + " ".join(bad or ["/health"])), file=sys.stderr)
sys.exit(0 if result["ok"] else 1)
