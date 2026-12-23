# putnami-ts

The `api` workload ([api/SPEC.md](../../SPEC.md)) on Putnami's TypeScript framework, on Bun.

| Item | Value |
|---|---|
| Framework | `@putnami/application`, `@putnami/database`, `@putnami/runtime` 0.7.0 |
| CLI | `putnami` 0.7.0, pinned by the workspace (`putnami pin`, in `putnami.lock.json`) |
| Runtime | Bun 1.4.5, pinned by the workspace (`putnami.lock.json`) |
| Data access | `@putnami/database`: a repository with plain SQL, migrations applied at start-up (`sql({ autoApply: true })`), default pool of 10 connections |
| Reviewer | none yet |

## Workspace

A standalone Putnami workspace, created with `putnami init` from the `typescript-server` template (moved to 0.7.0 by `putnami upgrade --version 0.7.0`), and never built from the framework's sources. `tasks-api/` holds the service: file-based routes under `src/api/`, the table and its migration in `src/db/tasks.ts`, and the check route's per-item validation in `src/validation.ts`, with the framework's `validateSchema`.

## Profiles

The profiles are the rungs of a ladder ([api/SPEC.md](../../SPEC.md), "Ladder"): each adds one layer to the rung below, through documented options only. `bare` and `minimal` are the floor pair's side.

| Rung | Profile | What it adds | Options |
|---|---|---|---|
| 1 | `bare` | Nothing: the server with its per-request work off | `http({ secure: false, httpMethods: false, requestTimeoutMs: 0, maxBodySizeBytes: 0, contentNegotiation: false, asyncContext: false })`, no `logger()` |
| 2 | `minimal` | The async request context: `useContext()`, the request fields of logs, spans and queries, the request-scoped DI | `asyncContext` back to its default (on) |
| 3 | `secure` | The secure defaults of `http()`: origin guard, security headers (HSTS on secured requests included), `HEAD`, `OPTIONS` and `405`, the 30 s request deadline, the 1 MiB body limit | `http({ contentNegotiation: false })` |
| 4 | `logged` | The structured request log: every record written during a request carries its method and route; the completion record (status, duration, outcome) is written at `error` for a failed request, at `debug` otherwise, so the default `info` level writes none for a request that succeeds | `logger()` |
| 5 | `default` | Content negotiation: an answer in the format `Accept` asks. The starter as shipped | `http()`, `logger()` |
| 6 | `observed` | Telemetry: the `http.server.*` metrics of every request, pushed every 60 s; a trace of the first 100 requests, then of 1 % of them, with a span per query; the log records pushed to the collector instead of stdout | the `default` image, started with `OTEL_EXPORTER_OTLP_ENDPOINT` (the documented defaults otherwise), as Putnami Cloud starts a workload |

Putnami 0.7.0 sends no request id header: a request's trace id is in its log records and spans only.

## Image

```bash
putnami install
putnami package --projects tasks-api --docker-load --docker-tag bench   # image tasks-api:bench
```

The harness (`api/harness/build.sh`) runs these on the bench machine once per profile, and tags each image `api-putnami-ts-<profile>`; `observed` runs the `default` image. The `default` build also generates the routes of the server with telemetry on, so `observed` serves generated routes: its log has no "generated routes not served". Before each build it writes the profile into `tasks-api/src/profile.ts` (`builtProfile`), and puts the file back after.

One image per profile, because `putnami build` generates the routes (`.gen/src/http/routes.gen.ts`) for one server shape, which the profile's `http()` options set. A server of another shape serves the compiled routes, and logs "generated routes not served". The build does not read `PROFILE` from the environment: with one image for every profile, only `default` would serve generated routes.
