# Putnami bench

Reproducible benchmarks of Putnami against other frameworks and tools. Every number comes with its method, its machine, the code of every subject and its raw data, so anyone can run it again and check it.

> **Results of `web`**, in campaigns that never share a table:
>
> - [2026-12-16-web-reference](results/2026-12-16-web-reference/README.md): `@putnami/web` 0.7.0, each framework on the runtime its documentation presents first.
> - [2026-12-16-web-bun](results/2026-12-16-web-bun/README.md): `@putnami/web` 0.7.0, every framework on one shared runtime, Bun.
> - On `@putnami/web` 0.6.2: [2026-12-07-web-reference](results/2026-12-07-web-reference/README.md) and [2026-12-07-web-bun](results/2026-12-07-web-bun/README.md).

> **Results of `api`:**
>
> - [2026-12-16-api-reference](results/2026-12-16-api-reference/README.md): Putnami 0.7.0 and its ladder, against plain Bun, Elysia and Hono on Bun, and NestJS, Express and Fastify on Node.js.

## Categories

Benchmarks are organized by kind of application. Each category has one workload, written in its `SPEC.md`, and every subject implements that workload.

| Category | Workload | Subjects | Spec |
|---|---|---|---|
| `api` | An HTTP API over PostgreSQL: a health route, CRUD on tasks, and a CPU-bound validation route | Putnami (TypeScript), Elysia, Hono, NestJS, Express, Fastify. Floor: `Bun.serve` with no framework | [api/SPEC.md](api/SPEC.md) |
| `web` | Server-rendered React 19 pages, rendered at each request, then served from each framework's own cache | `@putnami/web`, Next.js (App Router and Pages Router), React Router, TanStack Start, Astro, Vike, Waku. Floor: React alone, on Bun and on Node.js | [web/SPEC.md](web/SPEC.md) |

More categories, such as monorepo tooling, join this repository once their own campaigns are ready.

The KPIs ([KPIS.md](KPIS.md)) cover runtime cost, start-up and footprint, the features each profile has, checked from outside (`api`), the client (bytes, paint, hydration) and the behavior of each framework's cache (`web`).

## Principles

The full method is [METHOD.md](METHOD.md). In short:

- **Fixed CPUs, CPU time per request.** Services run on dedicated, pinned cores of one reference machine. The headline measure is CPU time per request at one CPU, not requests per second on a machine of unknown size.
- **Runtimes.** A campaign runs each framework on the runtime its documentation presents first, with a floor subject on each runtime, or every framework on one shared runtime it names.
- **Profiles.** `default` is what the framework's starter and documentation produce. `minimal` turns off, through documented options only, the work a framework does on each request beyond the page (`ETag`, compression, a request log, security headers), so every subject does the same work. `bare` turns more of a framework's own work off: in `api`, its async request context too, to compare its floor with a stack that has none. Putnami's ladder adds one layer of operability per profile (protections, a request log, telemetry), to show what each layer costs. The bench writes no feature into a subject. A comparison always pairs profiles with the same features: each subject at its floor, or two rungs of the ladder.
- **Behavior is measured, not declared.** Black-box probes check every API for the same behaviors (body limits, security headers, origin checks, deadlines, validation errors, request ids, request logs, telemetry), record each page's headers, compression and log lines, and check each framework's cache: caching headers, `304`, isolation between users, CSP on a cache hit, freshness after a revalidation.
- **Released versions only**, for every subject, Putnami included.
- **No composite score.** Each KPI stands on its own; weighting them is a choice this repository does not make.
- **Everything is published**: subjects, harness, machine definition and raw data, including where Putnami loses.

## Layout

| Path | Content |
|---|---|
| `METHOD.md` | The method shared by every category: machine, isolation, rounds, profiles, campaigns, publication rules |
| `KPIS.md` | Every KPI: definition, unit, how it is measured |
| `<category>/SPEC.md` | The workload every subject implements, its scenarios and its reference level of protection |
| `<category>/subjects/<subject>/` | One implementation, with a README: versions, profiles, how its image is built, who reviewed it |
| `<category>/harness/` | The scripts that measure the category |
| `machines/` | Reference machine cookbooks and scripts |
| `results/<campaign>/` | One campaign: manifest, summary, long-format results and raw data ([results/README.md](results/README.md)) |

## Run it

The reference machine is a Google Cloud C4 virtual machine, created, tuned and destroyed from a workstation: [machines/gcp-c4.md](machines/gcp-c4.md). Any Linux machine with Docker runs the harness; only the reference machine produces published numbers.

## Contributing

A subject is code like any other: if a subject does not do justice to its framework, open a pull request on it. Its README says which profile each change belongs to; a profile other than `default` uses only the framework's documented options and official plugins.

Every framework and tool measured here is told so, by an issue on its repository, and its maintainers' advice is welcome at any time: a correction or an optimization they recommend is measured again and the published results are updated ([METHOD.md](METHOD.md), section 6).

## License

[MIT](LICENSE). Each framework a subject uses keeps its own license.
