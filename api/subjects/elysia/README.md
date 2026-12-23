# elysia

The `api` workload ([api/SPEC.md](../../SPEC.md)) on Elysia, on Bun.

| Item | Value |
|---|---|
| Framework | `elysia` 1.4.32, with `@sinclair/typebox` 0.34.52 (its schema library) |
| Runtime | Bun 1.4.5 (`oven/bun:1.4.5`) |
| Data access | `Bun.SQL`, at most 10 connections, plain SQL: Elysia ships no data layer, so the subject uses its runtime's driver (api/SPEC.md); migrations in `src/migrate.ts` |
| Validation | Elysia's `t` schemas on every route; `POST /tasks/check` checks each item with the same schema, compiled once with TypeBox. TypeBox's `minLength` and `maxLength` count UTF-16 code units: the title's 200-character limit is a count of Unicode code points (`[...title].length`) after the schema, in the routes and in `POST /tasks/check`, as api/SPEC.md asks. Until 2026-12-16 the schema's `maxLength: 200` did the count: it rejected titles of 101 to 200 astral characters, and did less work on `check` |
| Reviewer | none yet |

Elysia answers a failed validation with `422` by default; the subject's `onError` maps it to the `400` the spec asks for.

## Profiles

| Profile | What changes |
|---|---|
| `default` | Elysia as its documentation shows, no plugin added. Elysia has no async request context and no per-request work that an option turns off, so it has no `minimal`: `default` is its side of the floor pair ([api/SPEC.md](../../SPEC.md), "Pairs") |

## Image

```bash
docker build -t api-elysia .
```
