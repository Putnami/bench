# nestjs

The `api` workload ([api/SPEC.md](../../SPEC.md)) on NestJS, on Node.js, with its default platform, Express.

| Item | Value |
|---|---|
| Framework | `@nestjs/core`, `@nestjs/common` and `@nestjs/platform-express` 12.7.0, laid out as the `nest new` starter (ES modules, `nest build`) |
| Runtime | Node.js 26.15.0 LTS (`node:26.15.0`, run on `node:26.15.0-slim`, both by digest) |
| Data access | `pg` 8.23.1, a `Pool` of at most 10 connections, plain SQL: Nest ships no data layer, so the subject uses its runtime's driver (api/SPEC.md); migrations in `src/database.ts`, applied before the application starts |
| Validation | `ValidationPipe` with `class-validator` 0.15.1 and `class-transformer` 0.5.1, as Nest's validation guide shows; `ParseUUIDPipe` on `{id}`; `POST /tasks/check` checks each item with the class of `POST /tasks`. The title's length is a custom decorator (`CodePointLength`, a count of Unicode code points): class-validator's `Length` counts a character and its variation selector as one, so it accepted titles of 201 code points, which PostgreSQL then refused (`500`). Until 2026-12-16 the subject used `Length` |
| Reviewer | none yet |

The starter's telemetry module (`@nestjs/observe`) is left out: it needs a collector, and the bench prices telemetry on Putnami's ladder only (api/SPEC.md, "Ladder").

## Profiles

| Profile | What changes |
|---|---|
| `default` | Nest as its documentation shows: Express's JSON and URL-encoded body parsers (100 KB limit), ETag, `X-Powered-By` |
| `minimal` | What Express does on each request by default, off: no ETag, no `X-Powered-By`, the JSON body parser only. Its side of the floor pair ([api/SPEC.md](../../SPEC.md), "Pairs") |

The service reads `PROFILE` at start-up; every profile runs the same image.

## Image

```bash
docker build -t api-nestjs .
```

`npm ci`, `npm run lint` and `npm run build` work as usual.
