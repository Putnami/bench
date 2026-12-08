# vike

The `web` workload ([web/SPEC.md](../../SPEC.md)) on Vike with `vike-react`, behind Hono.

| Item | Value |
|---|---|
| Framework | `vike` 0.4.271, `vike-react` 0.6.33, `@vikejs/hono` 0.4.1, `hono` 4.13.23; `react`, `react-dom` 19.3.1 |
| Runtime | Subject `vike`: Node.js 24.23.0 (`node:24.23.0-alpine`). Subject `vike-bun`: Bun 1.4.5 (`oven/bun:1.4.5-alpine`), for a campaign on Bun ([On Bun](#on-bun)) |
| Parts | A ([render/](render/README.md)), B ([cache/](cache/README.md)), C (in the images of A and B) |
| Reviewer | none yet |
| Review request | [vikejs/vike#3863](https://github.com/vikejs/vike/issues/3863), opened on 2026-12-08 |

## Profiles

| Profile | What changes |
|---|---|
| `default` | Vike's production server as documented, no option added |
| `minimal` | `prod.static: false` turns off Vike's static file server, and `+server.ts` adds the same srvx `staticMiddleware` back with `compress: false` and `etag: false`: no compression, no `ETag` on files and pre-rendered pages. [profiles/minimal.env](profiles/minimal.env) sets `PROFILE=minimal`. Same image |

## Pairs

- **Floor-pair side:** `minimal` ([web/SPEC.md](../../SPEC.md#pairs)).
- **Work the other side may not do:** `Last-Modified` on files and pre-rendered pages (part B), as srvx sends it.
- **Hydration payload:** full-page hydration (vike-react), the data serialized into the page. Kept as shipped; part C and the parity record report its bytes.

## Images

`web/harness/build.sh` builds `web-vike-render` and `web-vike-cache` on the bench machine, for its CPU architecture.

## On Bun

The subject `vike-bun` runs this subject on Bun, for a campaign on Bun ([METHOD.md](../../../METHOD.md), section 2). It has the same sources, lockfile and profiles; only the runtime, and the build where the docs followed set one for Bun, differ.

| Item | Value |
|---|---|
| Docs followed | Vike's self-hosting page: the server `vike build` writes starts with `node ./dist/server/index.mjs`, "or Bun/Deno" ([Self-host](https://vike.dev/self-host)). Vike's server page lists Express and Fastify as not working on Bun; the subject uses Hono ([Server](https://vike.dev/server)) |
| Image | The `bun` target: the same build and production dependencies, then `bun ./dist/server/index.mjs` on `oven/bun:1.4.5-alpine`. The server imports `srvx`, which resolves to its Bun adapter, `Bun.serve`, on Bun |
| Profiles | The same as `vike`: `minimal` sets `PROFILE=minimal`, same image |

`web/harness/build.sh` builds its images with the Dockerfile's `bun` target, tagged `web-vike-bun-<part>`.
