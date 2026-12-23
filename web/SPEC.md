# web — spec version 2

Every subject serves the same React 19 pages, rendered on the server. Part A renders every request with every cache off: it measures the framework's rendering. Part B serves pages from each framework's own cache: it measures that cache, what it does and what it costs. Part C loads the pages in a browser.

## Rules for every subject

- Production build, production mode, one process, listens on `PORT` (8080 in Docker).
- Each subject is written the way its framework's documentation shows: its router, its layouts, its server data API, its document head API, its cache API.
- No UI kit, no CSS framework: plain elements and inline styles, the same markup on every subject.
- An interactive page is interactive the way the framework ships it by default (full-page hydration, islands, or the React Server Components payload). The bench counts the bytes it costs.
- The image runs the subject the way its framework documents a deployment.

## Page classes

Each page has one class. The client KPIs (part C) compare the pages of one class at a time.

| Class | What it is | Pages |
|---|---|---|
| **document** | No interactive element. It takes the lightest mode its framework's documentation shows: putnami-web `.static()`, no client script | part B `/` |
| **interactive** | One interactive element, the counter. It ships the client code its framework needs for that element | part B `/static`, `/isr`, `/tagged`, `/user/cached`, `/user/live` |
| **per request** | Rendered for each request, every cache off. Each subject hydrates it the way its framework does by default | part A pages |

- **The document page of the other subjects:** their pre-rendered page, as each framework ships it. The current docs of Next.js and React Router show no page without client script. Vike documents HTML-only pages ([vike.dev/render-modes](https://vike.dev/render-modes)) for Vike itself, not for `vike-react`, which the subject uses. Each subject's review checks its framework for such a mode.
- **react-floor hydrates.** Part A: a client bundle hydrates the full page. Part B: the counter hydrates as a React island. It is the floor of a hydrated React page, on the server and in the browser.
- **astro hydrates nothing in part A.** Its per-request pages are HTML only, with no client script, as its documentation shows. Its interactive pages (part B) hydrate the counter as an Astro island.
- **putnami-web 0.6 and 0.7 cannot render a per-request page without hydrating it.** `.static()` is not allowed in part A. Its per-request pages ship the full client script, and the results show that loss.

## Pairs

A comparison pairs profiles with the same features ([METHOD.md](../METHOD.md), section 2). This spec sets no level of protection for `web`, so it has no `matched` profile and no reference pair.

In `web`, `minimal` is the subject with the work below off, through documented options only. Everything else stays as its framework ships it: hydration, its cache, and its answers to `HEAD` and `OPTIONS`. `Cache-Control` stays as each framework's cache API sets it. A subject whose `default` already does none of this work has no `minimal`.

| Work | In `minimal` |
|---|---|
| `ETag` on a page, rendered or pre-rendered | none, except the cached pages of putnami-web (below) |
| `X-Powered-By` | none |
| Compression (`Accept-Encoding`) | none |
| Request log | none |
| Security headers, CSRF cookie | none |

| Pair | Profiles | Features on both sides |
|---|---|---|
| Floor | putnami-web, next, next-pages, next-cc, react-router and vike `minimal`; tanstack-start, astro, waku, react-floor and react-floor-node `default`. A Bun variant has the profile of its subject | the spec's pages, each framework's hydration payload, each framework's answers to `HEAD` and `OPTIONS` |

The profile of a subject in the floor pair is its **compared profile**. Every table that compares subjects shows it.

**Runtimes.** putnami-web and react-floor run on Bun; every other subject runs on Node.js, the runtime its framework's deployment docs present first ([METHOD.md](../METHOD.md), section 2). `react-floor-node` serves the pages of `react-floor` on Node.js, with `node:http` and `renderToPipeableStream`, React's server API for Node.js streams. `react-floor` against `react-floor-node` prices the runtime alone; a framework against the floor of its own runtime prices the framework alone.

**A campaign on Bun** ([METHOD.md](../METHOD.md), section 2) runs every subject on Bun: putnami-web, react-floor, and the Bun variant of each other subject, `<subject>-bun` (`next-bun`, `next-pages-bun`, `next-cc-bun`, `react-router-bun`, `tanstack-start-bun`, `astro-bun`, `vike-bun`, `waku-bun`). A variant builds its subject's sources with the same lockfile and profiles; its subject's README, "On Bun", says how it runs there and which documentation it follows. react-floor is the floor of every subject, so a framework against react-floor prices the framework alone, on one runtime. `web/harness/campaign.sh --runtime bun` runs it.

**From React to the defaults.** For each subject with more than one profile, the summary shows, on the representative pages (Scenarios), the floor of its runtime, then each of its profiles. For putnami-web:

| Step | What it adds |
|---|---|
| `react-floor` | React alone on Bun: the floor |
| putnami-web `bare` | The framework's own work: routing, layouts, data loading, its hydration output. A diagnostic, never compared head to head |
| putnami-web `minimal` | The automatic `HEAD` and `OPTIONS` answers. The compared profile |
| putnami-web `default` | The `logger()` middleware (at the default level it writes no line per request), the HTTP protections (security middleware, request deadline, body size limit), the page security headers, the CSRF cookie, and from 0.7 the compression of page HTML (Brotli or gzip, to a request that accepts it) |

- **The price of the defaults:** `default` − `minimal` for every subject that has a `minimal`, and `minimal` − `bare` for putnami-web. The summary has one table per part, from `cpu_per_request`.
- **As shipped:** the `default` of next, next-pages and next-cc (`ETag`, `X-Powered-By`, compression), of react-router (a request log, compression, the `ETag` of a pre-rendered page) and of vike (compression of static files and pre-rendered pages, their `ETag`). Measured, never head to head.

Work one side of a pair does and the other does not:

- **putnami-web:** sends its client JavaScript and CSS gzipped, also to a request without `Accept-Encoding`. No option turns it off.
- **putnami-web:** an `ETag` on the part B pages `/`, `/static`, `/isr` and `/tagged`, in every profile: `etag: true`, as `rendering-modes.md` shows. It computes the `ETag` once per cached document, so a cache hit does no work for it. The other subjects' `minimal` sends none.
- **astro:** a weak `ETag` and `Last-Modified` on pre-rendered pages (part B). The Node adapter has no option for them.
- **waku, vike `minimal`:** `Last-Modified` on pre-rendered pages (part B), no option.
- **Hydration payloads:** kept, each framework ships its own (rules above). Part C (`html_bytes`, `client_js_bytes`) and the parity record report their bytes per subject.

**`ETag` and `304`.** The runtime load sends no `If-None-Match`, so every answer is a full `200`: an `ETag` changes the CPU of a page only by the work of computing it. The cache-behavior scenario sends one `If-None-Match` per page, and reports `304`, a full `200`, or no `ETag`. A `304` saves the transfer of the page, never its render: the cache hit already skipped that.

The parity check (`web/harness/tools/parity.py`) measures this work: each page's headers and security headers, the `Content-Encoding` a browser's `Accept-Encoding` gets, the scripts sent compressed to a request that asks for no encoding, the status of `HEAD /` and `OPTIONS /`, and the log lines per request. The campaign summary lists them per subject and profile. It reports and never fails a subject.

## Shared markup

Root layout, around every page except `/health`:

- document title `SSR bench`, `lang="en"`;
- `<header>` with `<strong>SSR bench</strong>` and a `<nav>` of three links (part A: `/`, `/table/100`, `/nested/a/b/c`; part B: `/`, `/static`, `/user/cached`);
- `<main>` holding the page;
- `<footer>` with the text `Rendered on the server`.

A path that no route matches answers `404`.

## Part A: rendering

No page, data or fetch cache, no static generation: each request renders. Data is built in memory for each request.

| Route | Content | Measures |
|---|---|---|
| `GET /health` | `200`, body `ok`, no layout | the floor of the HTTP stack |
| `GET /` | `<h1>Hello SSR</h1>` and one `<p>` | the fixed cost of a page render |
| `GET /table/:rows` | `rows` from the path (an integer from 1 to 5000, else `404`); the server data API builds `rows` items `{ id: i, name: "Item i", price: (i * 1.5).toFixed(2) }`; the page renders `<h1>Table {rows}</h1>` and a `<table>` with a `<thead>` (Id, Name, Price) and one `<tr>` per item. Measured at 100 and 1000 | render cost per element, data serialization |
| `GET /nested/a/b/c` | Three nested layouts below the root one, at `/nested`, `/nested/a`, `/nested/a/b`; each renders a `<section>` with `<h2>Level {n}</h2>` and a `<nav>` of five links (`#l{n}-1` to `#l{n}-5`) around its children; the page renders `<h1>Nested</h1>` | routing and layout composition |
| `GET /stream` | `<h1>Stream</h1>` at once, then a Suspense boundary with the fallback `<p>Loading</p>` around a list that waits 20 ms on the server and renders 50 `<li>Entry {i}</li>` | streaming: first content against last byte |

**Parity check.** Before any measure, every page of every subject must answer `200` with the same visible text: tags, scripts and styles removed, whitespace collapsed, Suspense fallbacks and framework markers dropped, compared as a sorted list of words. A subject that answers from a cache, or renders another page, does not reach the measures.

## Part B: the cache against the cache

Each page uses its framework's own cache API for the mode the page names. No CDN, no reverse proxy: HTTP headers are recorded, not used.

- Data comes from `fetchRows(count, prefix)`: a 20 ms wait (a database or an upstream API), then `count` rows `{ id: i, name: "<prefix> i", price: (i * 1.5).toFixed(2) }`. A cache hit does not wait those 20 ms.
- `fetchRows` counts its calls. On `SIGUSR2`, the process prints `bench-fetches <calls>` on its standard output; the first call sets that handler, so loading the module does nothing. The harness reads the count before and after each measured window: the calls per answer (`fetches_per_request`, [KPIS.md](../KPIS.md)) say how many answers were not cache hits.
- The content version is a process-wide integer starting at 1; `POST /publish` increments it, invalidates the pages that show it with the framework's on-demand revalidation, and answers `{ "version": n }`.
- The user is the `uid` cookie, a positive integer; no cookie is a guest.
- Every page but `/health` and `/` has one interactive element, `<button id="counter">Clicked {n}</button>`, that counts clicks once the page has hydrated. `/` is the document page (Page classes).

| Route | Mode | Content |
|---|---|---|
| `GET /health` | none | `ok` |
| `GET /` | static | `<h1>Hello cache</h1>` and a paragraph |
| `GET /static` | static, rendered at build | `<h1>Static</h1>`, the counter, a table of `fetchRows(1000)` |
| `GET /isr` | revalidated every 5 s | `<h1>ISR</h1>`, `Generated at <span id="generated-at">{render time}</span>`, the counter, `fetchRows(1000)` |
| `GET /tagged` | revalidated on demand, tag `content` | `<h1>Tagged</h1>`, `Content version <span id="version">{version}</span>`, the counter, `fetchRows(1000)` |
| `GET /user/cached` | per user, 60 s | `<h1>Hello user {uid}</h1>`, the counter, `fetchRows(100, "User {uid} item")`; a guest gets `<h1>Hello guest</h1>`, the counter and no rows |
| `GET /user/live` | none | the same page as `/user/cached`, rendered for every request: the reference |
| `POST /publish` | | increments the content version, revalidates `content` |

Where a framework has no cache for a mode, its subject does what its documentation offers instead, and the results say so.

**One process.** The service is one process, and its cache lives in that process's memory. `POST /publish` invalidates that copy, and `/tagged` measures nothing else: with several instances and in-memory caches, each one holds its own copy, and a purge on one does not reach the others. A deployment on several instances needs a shared cache, or an invalidation sent to each of them, which this category does not measure.

**Hits and regenerations.** `/isr` is regenerated during the measured window, once its content is 5 s old, so its `cpu_per_request` holds the cache hits and the regenerations together. `fetches_per_request` separates them: it counts the regenerations per answer. Where the framework caches `/tagged`, that page is the reference on hits alone: nothing invalidates it during the window.

### Variants of a page

A subject can serve a page a second way its framework documents, on a route of its own below the page: same text, another cache option. A variant passes the parity check of its page. It runs `runtime` for the compared profile, after the spec's pages, and the ISR freshness check. The summary shows a page and its variants in a table of their own; no table that compares subjects shows a variant.

| Subject | Variant | What differs from `/isr` |
|---|---|---|
| next-cc | `/isr/short` | A short-lived cache, `cacheLife({ stale: 5, revalidate: 5, expire: 60 })`: Next.js leaves it out of the prerender and puts it into the page on every request |
| next-cc | `/isr/page` | `'use cache'` on the page, not on a component inside `<Suspense>` |

## Part C: the page in a browser

Chromium, empty cache, CPU slowed 4 times, no network throttling, 10 loads per page, median: `lcp`, `tbt`, `html_bytes`, `client_js_bytes`, and `hydrated` (the counter counts after a click, on a page that has it).

| Page | Class |
|---|---|
| part A `/`, `/table/100` | per request |
| part B `/` | document |
| part B `/static`, `/user/cached` as user 7 | interactive |

## Publication

Publishing is not what scales: the reads of `/tagged` after a publish are. The `POST /publish` is timed and reported, never compared. The bench measures who pays the rebuild of `/tagged`, what it costs, and what the readers see.

- **One reader:** 10 rounds. Each round sends `POST /publish`, then one `GET /tagged`, then polls `/tagged` until it shows the new version (30 s at most).
- **Who pays the rebuild:** the background, when the first read is stale; else the first `GET`, when it takes 20 ms or more (the data wait of `fetchRows`); else the `POST`, when it takes 20 ms or more. The majority of the 10 rounds gives the answer.
- **Rebuild CPU:** the service's CPU from the `POST` until the service is idle again (under 300 µs of CPU in 100 ms), minus the CPU of one cache hit. It includes the `POST`.
- **64 readers:** 10 rounds. Each round sends `POST /publish`, then 64 `GET /tagged` at once. The bench records their latency, how many see the new version, and their CPU minus the CPU of 64 cache hits. That CPU divided by the rebuild CPU gives the rebuild equivalents: about 1 when the framework rebuilds once for all readers, up to 64 when it rebuilds once per reader. It is a ratio of CPU, not a count: readers that wait for a rebuild can cost less than cache hits, so a value under 1 means one rebuild.

## Scenarios

Each scenario runs the compared profile of every subject (Pairs). The other profiles run `runtime` on the representative pages, and `cache-behavior` once. The **representative pages** are part A `/` and `/table/1000`, part B `/static` and `/user/live`.

| Scenario | What runs | Rounds | KPIs |
|---|---|---|---|
| `runtime` | Part A pages at saturation, service pinned to 1 CPU; part B pages as cache hits. The user pages go through 1,000 users in turn, each user's page requested once before the warm-up; `/user/cached` runs a second time for user 1 alone, its control (`/user/cached as user 1`). Every page for the compared profile, the representative pages for the other profiles | 5 | `cpu_per_request`, `peak_rps`, `memory_under_load`, `bytes_per_request`; part B: `fetches_per_request` |
| `runtime-quota` | The same with `--cpus=1` over the four service cores: the anchors (react-floor, putnami-web), part A `/` and `/table/1000` | 5 | the same |
| `fixed-rate` | Part A `/` and `/table/1000`, part B `/static`, each at the campaign's fixed rate: half the lowest `peak_rps` of the subjects on that page, computed once per campaign on the reference machine and published with its results (`rates.json`; [METHOD.md](../METHOD.md), section 5). A partial update runs at the rates of its campaign | 3 | `latency_p50`, `latency_p99` |
| `timing` | Unloaded, one client, every page | 3 | `ttfb`, `first_content`, `last_byte` |
| `browser` | Part C | 3 | client KPIs |
| `cache-behavior` | Caching headers and `304` of each page; isolation (50 users, 500 requests, 16 at a time, no answer carries another user's page); CSP on a cache hit; ISR freshness (`/isr` polled every 50 ms for 21 s); publication (above); hydration from the cache. Once for the profiles other than the compared one | 3 | `cache_headers`, `conditional_get`, `user_isolation`, `csp_from_cache`, freshness times, `publish_*` |
| `startup` | 4 cold starts per round: 20 in all | 5 | start-up and footprint KPIs |

A result is the median of its rounds, with their minimum and maximum. `web/harness/campaign.sh` takes these rounds as its defaults, and `--rounds-of` changes them.
