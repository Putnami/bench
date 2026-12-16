# express

The `api` workload ([api/SPEC.md](../../SPEC.md)) on Express, on Node.js.

| Item | Value |
|---|---|
| Framework | `express` 5.3.0, the newest release on 2026-12-16 |
| Runtime | Node.js 26.15.0 LTS (`node:26.15.0`, run on `node:26.15.0-slim`, both by digest); TypeScript compiled with `tsc` |
| Data access | `pg` 8.23.1, a `Pool` of at most 10 connections, plain SQL: Express ships no data layer, so the subject uses its runtime's driver (api/SPEC.md); migrations in `src/migrate.ts`, applied at start-up under an advisory lock |
| Validation | Hand-written checks in `src/validate.ts`, the bun subject's: Express ships no validation library. A title counts Unicode code points |
| Reviewer | none yet |

Express answers an unknown path with its own `404` page. A body it cannot parse (`400`) or a body over the limit (`413`) goes to the subject's error handler, which answers JSON without a stack trace.

## Profiles

| Profile | What changes |
|---|---|
| `default` | Express as its documentation shows: `express.json()` (100 KB limit), `ETag`, `X-Powered-By`, `app.listen` |
| `minimal` | What Express does on each request by default and an option turns off, off: no `ETag`, no `X-Powered-By`. `express.json()` keeps its 100 KB limit, and Express's router still answers `HEAD` and `OPTIONS`: no option turns them off. Its side of the floor pair ([api/SPEC.md](../../SPEC.md), "Pairs") |

The service reads `PROFILE` at start-up; every profile runs the same image.

## Image

```bash
docker build -t api-express .
```

`npm ci`, `npm run lint` and `npm run build` work as usual.
