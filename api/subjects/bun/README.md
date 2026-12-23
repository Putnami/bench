# bun

The `api` workload ([api/SPEC.md](../../SPEC.md)) on Bun alone: `Bun.serve` with its route table, `Bun.SQL` with plain SQL. An anchor of the category.

| Item | Value |
|---|---|
| Runtime | Bun 1.4.5 (`oven/bun:1.4.5`, run on `oven/bun:1.4.5-distroless`) |
| Data access | `Bun.SQL`, at most 10 connections; migrations in `src/migrate.ts`, applied at start-up under an advisory lock |
| Validation | Hand-written checks in `src/validate.ts`: Bun ships no validation library |
| Reviewer | none yet |

## Profiles

| Profile | What changes |
|---|---|
| `default` | `Bun.serve` as documented, no option added. It does no work on each request beyond the routes, so it has no `minimal`: it is the floor pair's anchor ([api/SPEC.md](../../SPEC.md), "Pairs") |

## Image

```bash
docker build -t api-bun .
```

`bun install`, `bun run lint` and `bun test` work as usual; the tests need a PostgreSQL (`TEST_DATABASE_URL`).
