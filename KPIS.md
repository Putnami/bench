# KPIs

Every KPI the `web` category reports ([web/SPEC.md](web/SPEC.md)). The id is the `kpi` column of the long-format results ([results/README.md](results/README.md)). Units are fixed: a KPI never changes unit between campaigns.

## Runtime

| Id | Unit | Definition | How |
|---|---|---|---|
| `cpu_per_request` | µs | CPU time the service spends per answered request, at saturation | cgroup `cpu.stat` `usage_usec` delta over the measured window, divided by the answers with the expected status |
| `peak_rps` | requests/s | Answers per second at saturation | wrk, 64 connections, 20 s, after a 5 s warm-up |
| `latency_p50`, `latency_p99` | ms | Latency at the page's fixed rate (`web/harness/rates.json`) | oha, open loop, latency corrected, 20 s |
| `memory_under_load` | MiB | Peak memory of the service during the measured window | cgroup `memory.peak`, reset before the window |
| `bytes_per_request` | KiB | Bytes the service sends per answer at saturation, headers included, uncompressed: no client sends `Accept-Encoding` | wrk's bytes read over the measured window, divided by its requests |

## Start-up and footprint

| Id | Unit | Definition | How |
|---|---|---|---|
| `start_to_ready` | ms | From the container's start to the first `200` on `/health` | a client already running polls every 5 ms; Docker's start event is time zero; 4 starts per round, 20 in all |
| `start_to_first_query` | ms | From the container's start to the first `200` on the page `/` | same |
| `first_request` | ms | Latency of the first real request after ready, before any warm-up | same run, one request |
| `memory_idle` | MiB | Memory of the service 5 s after ready | cgroup `memory.current` |
| `image_size` | MiB | Size of the service's image, uncompressed and compressed | `docker image inspect`, and the compressed layers in the registry format |

## Client

| Id | Unit | Definition | How |
|---|---|---|---|
| `ttfb`, `first_content`, `last_byte` | ms | Time to first byte, to the first meaningful content, to the last byte, unloaded | one client, 50 requests, median |
| `html_bytes`, `client_js_bytes` | KiB | Bytes of the document and of the JavaScript the page loads, raw and gzip | the page's network requests in Chromium |
| `lcp`, `tbt` | ms | Largest contentful paint and total blocking time | Chromium, empty cache, CPU slowed 4 times, 10 loads, median |
| `hydrated` | yes/no | The page's interactive element works after load | Chromium clicks it and reads the result |

## Cache (part B)

| Id | Unit | Definition | How |
|---|---|---|---|
| `fetches_per_request` | fetches/request | Calls of `fetchRows` during the runtime window, per expected answer: 0 when every answer is a cache hit, 1 on `/user/live`, rendered for every request. On a page that calls `fetchRows` once per render, the share of answers rendered. It also counts the calls of the requests still in flight when the window closes, up to 64: on `/user/live` it reads slightly above 1 | `SIGUSR2` to the service before and after the window, each answered by its count of calls in its log ([web/SPEC.md](web/SPEC.md), part B) |
| `cache_headers` | header | The `Cache-Control` the page sends | one request |
| `conditional_get` | status | The answer to a request carrying the page's `ETag` in `If-None-Match`: `304`, a full `200`, or `no etag` when the page sends none. The runtime load sends no `If-None-Match` | one request per page |
| `user_isolation` | wrong answers | Answers that carry another user's page | 50 users, 500 requests, 16 at a time |
| `csp_from_cache` | yes/no | A page served from the cache carries a CSP that allows the nonces of its own HTML | one cache hit |
| `hydrated_from_cache` | yes/no | The page's interactive element works on a page served from the cache | Chromium clicks it and reads the result |
| `isr_age_p50`, `isr_age_max` | ms | Age of the `/isr` page served: the time of the request minus the page's render time, once the content of the build is replaced | `/isr` polled every 50 ms for 21 s |
| `publish_rebuild_paid_by` | who | Who pays the rebuild of `/tagged` after a publish: `post`, `first-get` or `background` ([web/SPEC.md](web/SPEC.md), "Publication") | 10 publishes, majority |
| `publish_post` | ms | Latency of `POST /publish`. Reported, never compared | 10 publishes, median |
| `publish_first_get` | ms | Latency of the first `GET /tagged` after a publish | 10 publishes, median |
| `publish_first_request_fresh` | of 10 | Publishes whose first request after them already sees the new version | 10 publishes |
| `publish_rebuild_cpu` | µs | Service CPU from a publish until the service is idle, minus one cache hit. It includes the `POST` | 10 publishes, median |
| `publish_burst_cpu` | µs | Service CPU of a publish followed by 64 reads at once, minus 64 cache hits | 10 publishes, median |
| `publish_rebuild_equivalents` | rebuild equivalents | `publish_burst_cpu` divided by `publish_rebuild_cpu`: about 1 for one rebuild, up to 64 for one per reader. A ratio of CPU, not a count: under 1 means one rebuild | 10 publishes |
| `publish_burst_latency_p50`, `publish_burst_latency_max` | ms | Latency of the 64 reads after a publish | 10 publishes, 640 reads: median, maximum |
| `publish_burst_fresh` | of 64 | Reads of the 64 that see the new version | 10 publishes, median |
| `miss_latency`, `hit_latency` | ms | Latency of a user page for a user not seen before (miss), then for the same user (hit) | 30 new users, one miss and five hits each, median |
