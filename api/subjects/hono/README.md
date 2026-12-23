# hono

The `api` workload ([api/SPEC.md](../../SPEC.md)) on Hono, on Bun.

| Item | Value |
|---|---|
| Framework | `hono` 5.0.3 |
| Runtime | Bun 1.4.5 (`oven/bun:1.4.5`) |
| Data access | `Bun.SQL`, at most 10 connections, plain SQL: Hono ships no data layer, so the subject uses its runtime's driver (api/SPEC.md); migrations in `src/migrate.ts` |
| Validation | `zod` 4.6.7 through `@hono/zod-validator` 0.9.1, the validator Hono's documentation shows; `POST /tasks/check` checks each item with the schema of `POST /tasks` |
| Reviewer | none yet |

## Profiles

| Profile | What changes |
|---|---|
| `default` | Hono as its documentation shows, no middleware added |

Hono does no other work on each request by default, and has no async request context, so there is no `minimal` profile: `default` is its side of the floor pair ([api/SPEC.md](../../SPEC.md), "Pairs"). The service reads `PROFILE` at start-up.

## Image

```bash
docker build -t api-hono .
```

`bun install` and `bun run lint` work as usual.
