# api — spec version 1

Every subject serves the same HTTP API over PostgreSQL: a health route, CRUD on tasks, and a route that validates a large body without touching the database. The bench measures the framework and its runtime, not a database or an ORM.

## Data

PostgreSQL 17, table `tasks`. The service applies its migration at start-up when the table is missing.

| Column | Type | Rule |
|---|---|---|
| `id` | uuid | primary key, generated |
| `title` | text | required, 1 to 200 characters, counted in Unicode code points (PostgreSQL's `char_length`) |
| `done` | boolean | default false |
| `created_at` | timestamptz | default now() |

## Endpoints

JSON in, JSON out. A task is `{"id":"<uuid>","title":"...","done":false,"createdAt":"<RFC 3339>"}`.

| Method | Path | Success | Errors |
|---|---|---|---|
| GET | `/health` | `200 {"status":"ok"}`, no database call | |
| POST | `/tasks` | `201` task | `400` invalid body or title |
| GET | `/tasks/{id}` | `200` task | `404` unknown, `400` bad uuid |
| GET | `/tasks` | `200 {"items":[task...]}`, newest first, `?limit=` (default 20, max 100) | `400` bad limit |
| PATCH | `/tasks/{id}` | `200` task; the body may set `title` and `done` | `400`, `404` |
| DELETE | `/tasks/{id}` | `204` | `404` |
| POST | `/tasks/check` | `200 {"accepted":<n>,"rejected":[{"index":<i>,"field":"title"\|"done"}...]}` | `400` when the body is not `{"items":[...]}` |

`POST /tasks/check` validates each item of `{"items":[{"title":...,"done":...}, ...]}` with the same rules as `POST /tasks` (`done` optional) and answers which items it rejects, in index order. It does not touch the database: it is the CPU-bound route, where parsing, validation and serialization dominate. The measured body is `api/fixtures/check-1000.json`: 1,000 items, 100 of them invalid, about 60 KB. Its titles stay in the Basic Multilingual Plane, so their length is the same in UTF-16 code units and in code points: the fixture does not check how a subject counts, the suite `titles` does ("Conformance").

## Rules

- Listens on `PORT` (8080 in Docker) and reads `DATABASE_URL`.
- **Data access.** A framework that ships its own data layer uses it (Putnami's database packages, Encore.ts's `sqldb`). Any other framework uses its runtime's documented PostgreSQL driver with plain SQL: `Bun.SQL` on Bun, `pg` on Node.js. No ORM that the framework does not ship.
- **Pool.** At most 10 database connections.
- **Process.** One process.
- The image runs the subject the way its framework documents a deployment.

## Scenarios

| Scenario | What runs | Rounds | KPIs |
|---|---|---|---|
| `runtime` | Routes `health`, `get`, `list` (limit 20), `post` and `check` at saturation, service pinned to 1 CPU, 1,000 tasks seeded; after the `post` window, the rows it added are deleted and the table vacuumed | 5 | `cpu_per_request`, `peak_rps`, `memory_under_load` |
| `runtime-quota` | The same, with `--cpus=1` over the four service cores | 5 | the same |
| `fixed-rate` | Each route at its fixed rate (below), service pinned to 1 CPU, on the profiles of the tables of "Pairs": every rung of the ladder and each competitor's floor | 3 | `latency_p50`, `latency_p99` |
| `startup` | 4 cold starts per round against a migrated database, so 20 in 5 rounds | 5 | start-up and footprint KPIs |
| `toolchain` | The subject's documented install, lint, test, build and package, cold and warm | 1 | toolchain KPIs |
| `features` | The probes below, on each profile | 1 | features KPIs |
| `conformance` | The suites `base` and `titles` (below), on each profile | 1 | none: a failed check is a defect of the subject |

The load follows [METHOD.md](../METHOD.md), section 4: wrk with one thread per generator core, 64 connections; per route one request alone, a 5 s warm-up, a wait until the service is idle, then 20 s measured.

**Fixed rates.** Each route runs at half the slowest cell's `peak_rps` on that route, in a `runtime` campaign on the reference machine (`api/harness/rates.py`). The rates are part of this spec: every VM of a campaign runs at the same rates. They are set by the first VM campaign of this version of the spec, in `api/harness/rates.json`; until then the `fixed-rate` scenario has no rates and a campaign that asks for it stops.

**PostgreSQL** runs on its own four cores (10 to 13). A pass records the cores it uses: the service must saturate first, so PostgreSQL stays under 80 % of its cores in every pass.

## Reference level of protection

The protections a service exposed on the web needs. The feature probes (below) check them on every profile. The bench writes none of them into a subject: a competitor's profiles use only what its framework ships and documents, and Putnami's `secure` rung turns them on through `http()`'s options.

| Behavior | Requirement |
|---|---|
| Security headers | Every JSON answer carries `X-Content-Type-Options: nosniff` and `Content-Security-Policy: frame-ancestors 'none'` |
| Origin check | A `POST`, `PATCH` or `DELETE` whose `Sec-Fetch-Site` is `cross-site`, or, without it, whose `Origin` does not match the `Host`, gets `403` |
| Body limit | A body over 1 MiB gets `413` |
| Request deadline | A request not answered within 30 s gets `408`; an idle connection closes after 35 s |
| Methods | `HEAD` is answered on every `GET` route and `OPTIONS` on every route, with `Allow`; a known path with a wrong method gets `405` with `Allow` |
| Validation | An invalid body, parameter or query gets `400` with a JSON body and no stack trace |

CSRF tokens, CORS, rate limiting and compression stay off in every profile.

## Profiles

Every profile uses documented options only ([METHOD.md](../METHOD.md), section 2). No profile adds code written for the bench.

| Subject | `default` | `minimal` | Ladder rungs |
|---|---|---|---|
| putnami-ts | as shipped: the starter's `http()` and `logger()` | `http()` with its per-request work off: secure defaults, method handling, request deadline, body limit and content negotiation; no `logger()` | `bare`, `minimal`, `secure`, `logged`, `default`, `observed` ("Ladder") |
| bun, elysia, hono | as shipped | | |
| nestjs | as shipped: `ETag`, `X-Powered-By`, every body parser | `ETag`, `X-Powered-By` off, JSON parser only | |
| express | as shipped: `ETag`, `X-Powered-By`, `express.json()` (100 KB limit) | `ETag`, `X-Powered-By` off | |
| fastify | as shipped: prototype-poisoning checks of the JSON parser, `HEAD` routes, 1 MiB body limit | prototype-poisoning checks and `HEAD` routes off | |

A subject has a `minimal` when its framework does work on each request by default that a documented option turns off. Bun, Elysia and Hono do none, and have no async request context: their `default` is their floor.

## Ladder

putnami-ts's profiles are the rungs of a ladder. Each rung adds one layer of operability to the rung below, through documented options only, so the difference between two rungs is the cost of that layer. The rungs run Putnami 0.7.0.

| Rung | Profile | What it adds | Options |
|---|---|---|---|
| 1 | `bare` | Nothing: the server with its per-request work off, no async request context. The floor of a stack with no async request context (Bun, Elysia, Hono) | `http({ secure: false, httpMethods: false, requestTimeoutMs: 0, maxBodySizeBytes: 0, contentNegotiation: false, asyncContext: false })` |
| 2 | `minimal` | The async request context: `useContext()`, the request fields of logs, spans and queries, request-scoped DI. The floor with an async request context (NestJS, Express and Fastify have their own request objects) | `asyncContext` on, its default |
| 3 | `secure` | The secure defaults of `http()`: origin guard, security headers (HSTS on a secured request), `HEAD`, `OPTIONS` and `405`, the 30 s request deadline, the 1 MiB body limit | `http({ contentNegotiation: false })` |
| 4 | `logged` | The structured request log: every record written during a request carries its method and route; the completion record (status, duration, outcome) is written at `error` for a failed request and at `debug` otherwise, so the default `info` level writes no line for a request that succeeds | `logger()` |
| 5 | `default` | Content negotiation, an answer in the format `Accept` asks: the starter as shipped | `http()`, `logger()` |
| 6 | `observed` | Telemetry: the metrics `http.server.request_count` and `http.server.duration` of every request, pushed every 60 s; the trace of the first 100 requests, then of 1 % of them, at least one a minute, with a span per query, pushed at most 30 s after it ends; the log records pushed to the collector instead of stdout | the `default` image started with `OTEL_EXPORTER_OTLP_ENDPOINT`, the documented defaults otherwise, as Putnami Cloud starts a workload |

**Collector.** `observed` pushes OTLP/JSON over HTTP to a collector: `api/harness/tools/collector.py`, which answers each push `200` and counts it. It runs on the load generator's cores, so its CPU is not the service's; the service's own work to record, batch, serialize and send its telemetry is.

**Left out in 0.7.0.** No request id header: Putnami 0.7.0 sends none, a request's trace id is in its log records and spans only. No error report service: an error is a log record at `error`, pushed with the others in `observed`. A line per successful request needs `LOG_LEVEL=debug`, which is not a default: no rung sets it.

## Pairs

A comparison pairs profiles with the same features ([METHOD.md](../METHOD.md), section 2). Two tables:

| Table | Profiles | Ratio to |
|---|---|---|
| Floor, Bun and Node.js | putnami-ts `bare` and `minimal`; bun, elysia and hono `default`; nestjs, express and fastify `minimal` | bun `default` |
| Ladder | putnami-ts, every rung, in order | each rung: its delta in µs from the rung below, and that delta as a share of the `get` request of `bare` |

`bare` pairs with the stacks that have no async request context, `minimal` with those that have their own request objects. A ladder delta is quoted only where it exceeds the A/A gap of the campaign ([METHOD.md](../METHOD.md), section 3), as a share of the rung below.

Measured, never head to head: the `default` of every subject, as shipped.

Work one side of the floor pair does and the other does not:

- **nestjs `minimal`, express `minimal`:** a body limit, the 100 KB default of Express's JSON parser (`413`); the `check` body, about 60 KB, stays under it.
- **express `minimal`:** `HEAD` on every `GET` route, and `OPTIONS` with `Allow` on a known path: Express's router answers them, and no option turns them off.
- **fastify `minimal`:** a body limit of 1 MiB (`413`), and a request id for each request: no option turns them off.

## Conformance

Every subject passes, in every profile, the suites `base` and `titles` of `api/harness/checks/conformance.py` (`api/harness/conformance.sh`): a subject that fails a check is fixed before its numbers are quoted. `base` checks the endpoints above, `POST /tasks/check` on the measured fixture included. `titles` sends titles of 200 and 201 code points made of characters outside the Basic Multilingual Plane (two UTF-16 code units each), and of characters followed by a variation selector (U+FE0F), to `POST /tasks`, `PATCH /tasks/{id}` and `POST /tasks/check`: a subject that counts UTF-16 code units, or merges a character with its variation selector, answers otherwise and fails.

## Feature probes

Run against a started subject, on each profile (`api/harness/features.sh`). Each probe is one request, or one connection for the deadline. The protection probes say whether a profile gives each behavior of "Reference level of protection"; the operability probes, what a service shows of its requests to the people who run it.

**Protection.**

| Probe | Expected for the behavior to be present |
|---|---|
| `GET /health` | `200`, the security headers |
| `POST /tasks` with `{"title":"x"}` | `201`, the security headers |
| `POST /tasks` with `{` | `400`, JSON body, no stack trace |
| `POST /tasks` with an empty title | `400` |
| `POST /tasks` with a 1.1 MB body | `413` |
| `POST /tasks` with `Sec-Fetch-Site: cross-site` and a foreign `Origin` | `403` |
| `POST /tasks` with a foreign `Origin` only | `403` |
| `POST /tasks` with the service's own `Origin` | `201` |
| `PATCH` and `DELETE` with a foreign `Origin` | `403` |
| `GET /tasks/{unknown id}`, `GET /tasks/nope`, `GET /tasks?limit=0` | `404`, `400`, `400` |
| `HEAD /health`, `OPTIONS /tasks` | `200` with no body, `204` or `200` with `Allow` |
| `PUT /tasks` | `405` with `Allow` |
| `POST /tasks` sending its 100-byte body one byte every 5 s | `408` within 35 s |
| `GET /nope` | `404` |

Two answers are equal when their status codes and their security headers are equal. The wording of error bodies is not compared.

**Operability.**

| Feature | Probe | Present when |
|---|---|---|
| `request_id` | 20 `GET /tasks?limit=1`, before the protection probes | every answer carries one of `X-Request-Id`, `Request-Id`, `X-Correlation-Id`, `traceparent`, `traceresponse`, `X-Trace-Id`, `X-Cloud-Trace-Context`, `X-Amzn-Trace-Id`, with a value of its own |
| `request_log` | the lines the service writes to stdout and stderr while it answers those 20 requests, and in the 2 s after | 20 lines or more, each a JSON object |
| `telemetry` | after the protection probes, a graceful stop (`docker stop`, which lets the service flush), then the counts of the OTLP collector of a profile that pushes telemetry | the collector received at least one metric data point or one span |
