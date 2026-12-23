# fastify

The `api` workload ([api/SPEC.md](../../SPEC.md)) on Fastify, on Node.js.

| Item | Value |
|---|---|
| Framework | `fastify` 5.12.10, the newest release on 2026-12-16 |
| Runtime | Node.js 26.15.0 LTS (`node:26.15.0`, run on `node:26.15.0-slim`, both by digest); TypeScript compiled with `tsc` |
| Data access | `pg` 8.23.1, a `Pool` of at most 10 connections, plain SQL: Fastify ships no data layer, so the subject uses its runtime's driver (api/SPEC.md); migrations in `src/migrate.ts`, applied at start-up under an advisory lock |
| Validation | JSON Schema on every route, compiled by Ajv 8.20.0, Fastify's validator; `POST /tasks/check` checks each item with the schema of `POST /tasks`, compiled once. Ajv counts a string's length in Unicode code points. Response schemas serialize the answers (fast-json-stringify), as Fastify's documentation recommends |
| Reviewer | none yet |

**Type coercion.** Fastify's Ajv coerces types by default (`coerceTypes: 'array'`): a title `42` would pass as `"42"` and a `done` of `1` as `true`, which api/SPEC.md rejects (and `POST /tasks/check` would accept 910 items of the fixture, not 900). The subject gives the body its own Ajv without coercion, as Fastify's "Validation and Serialization" shows (`setValidatorCompiler`, one Ajv per HTTP part); the query string and the parameters keep Fastify's options, so `?limit=20` is an integer.

## Profiles

| Profile | What changes |
|---|---|
| `default` | Fastify as it ships: no logger, the JSON parser's prototype-poisoning checks, a `HEAD` route for each `GET` route, a 1 MiB body limit |
| `minimal` | What Fastify does on each request by default and an option turns off, off: `onProtoPoisoning` and `onConstructorPoisoning` `'ignore'` (the JSON parser no longer scans the body for `__proto__` and `constructor`), `exposeHeadRoutes: false`. The 1 MiB body limit and the request id of each request stay: no option turns them off. Its side of the floor pair ([api/SPEC.md](../../SPEC.md), "Pairs") |

The service reads `PROFILE` at start-up; every profile runs the same image.

## Image

```bash
docker build -t api-fastify .
```

`npm ci`, `npm run lint` and `npm run build` work as usual.
