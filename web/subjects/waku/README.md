# waku

The `web` workload ([web/SPEC.md](../../SPEC.md)) on Waku, the minimal React Server Components framework.

| Item | Value |
|---|---|
| Framework | `waku` 1.0.0-rc.6; part B adds `waku-cache` 0.0.2, the cache the Waku docs name (Waku has none); `react`, `react-dom` 19.3.1 |
| Runtime | Subject `waku`: Node.js 24.24.0 (`node:24.24.0-alpine`). Subject `waku-bun`: Bun 1.4.5 (`oven/bun:1.4.5-alpine`), for a campaign on Bun ([On Bun](#on-bun)) |
| Parts | A ([render/](render/README.md)), B ([cache/](cache/README.md)), C (in the images of A and B) |
| Reviewer | none yet |
| Review request | [wakujs/waku#2499](https://github.com/wakujs/waku/discussions/2499), opened on 2026-12-08 |

Waku 1.0 is a release candidate: no stable 1.0 exists yet.

`waku-cache` is experimental, and the usage Waku recommends is `render: 'static'`, with lazy slices for the parts that are dynamic and matter less ([answer of a Waku maintainer](https://github.com/wakujs/waku/discussions/2499)). `/` and `/static` use `render: 'static'`; `/isr`, `/tagged` and `/user/cached` need a cache, so their results are those of `waku-cache`.

## Profiles

| Profile | What changes |
|---|---|
| `default` | `waku start`, no option added |

## Pairs

- **Floor-pair side:** `default`: no ETag, no compression, no `X-Powered-By`, no request log ([web/SPEC.md](../../SPEC.md#pairs)).
- **Work the other side may not do:** `Last-Modified` on pre-rendered pages (part B), no option.
- **Hydration payload:** the React Server Components payload. Kept as shipped; part C and the parity record report its bytes.

## Images

`web/harness/build.sh` builds `web-waku-render` and `web-waku-cache` on the bench machine, for its CPU architecture.

## On Bun

The subject `waku-bun` runs this subject on Bun, for a campaign on Bun ([METHOD.md](../../../METHOD.md), section 2). It has the same sources, lockfile and profiles; only the runtime, and the build where the docs followed set one for Bun, differ.

| Item | Value |
|---|---|
| Docs followed | The Waku README, "Bun (experimental)": `src/waku.server.tsx` with the adapter `waku/adapters/bun`, built with `bun run --bun build` ([README of 1.0.0-rc.6](https://github.com/wakujs/waku/blob/v1.0.0-rc.6/README.md#bun-experimental)). The README gives no start command: the adapter writes `dist/serve-bun.js`, a `Bun.serve` server, and the image starts it |
| Image | The `bun-build` stage: the dependencies of the `build` stage, `waku.server.bun.tsx` (the README's server entry) copied to `src/waku.server.tsx`, then `bun run --bun build`. The `bun` target: `bun dist/serve-bun.js` on `oven/bun:1.4.5-alpine`; `Bun.serve` reads `PORT` |
| Profiles | `default`, as `waku` |
| Experimental | Waku marks its Bun adapter experimental |

`web/harness/build.sh` builds its images with the Dockerfile's `bun` target, tagged `web-waku-bun-<part>`.
