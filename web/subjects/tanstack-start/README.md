# tanstack-start

The `web` workload ([web/SPEC.md](../../SPEC.md)) on TanStack Start, deployed with Nitro's `node-server` preset.

| Item | Value |
|---|---|
| Framework | `@tanstack/react-start` 1.170.1, `@tanstack/react-router` 1.171.0, `nitro` 3.0.261103-rc; `react`, `react-dom` 19.3.1 |
| Runtime | Subject `tanstack-start`: Node.js 24.23.0 (`node:24.23.0-alpine`). Subject `tanstack-start-bun`: Bun 1.4.5 (`oven/bun:1.4.5-alpine`), for a campaign on Bun ([On Bun](#on-bun)) |
| Parts | A ([render/](render/README.md)), B ([cache/](cache/README.md)), C (in the images of A and B) |
| Reviewer | none yet |
| Review request | [TanStack/router#9121](https://github.com/TanStack/router/discussions/9121), opened on 2026-12-08 |

Nitro 3 is a release candidate: it is the version the hosting guide installs.

## Profiles

| Profile | What changes |
|---|---|
| `default` | The hosting guide's Node.js deployment, no option added |

## Pairs

- **Floor-pair side:** `default`: no ETag on rendered pages, no `X-Powered-By`, no compression, no request log ([web/SPEC.md](../../SPEC.md#pairs)).
- **Work the other side may not do:** none (part B serves no pre-rendered file, so the static `ETag` of Nitro never applies).
- **Hydration payload:** full-page hydration, the loader data serialized with seroval. Kept as shipped; part C and the parity record report its bytes.

## Images

`web/harness/build.sh` builds `web-tanstack-start-render` and `web-tanstack-start-cache` on the bench machine, for its CPU architecture.

## On Bun

The subject `tanstack-start-bun` runs this subject on Bun, for a campaign on Bun ([METHOD.md](../../../METHOD.md), section 2). It has the same sources, lockfile and profiles; only the runtime, and the build where the docs followed set one for Bun, differ.

| Item | Value |
|---|---|
| Docs followed | The hosting guide, "Bun": Nitro's `bun` preset, then `bun run .output/server/index.mjs` ([Hosting](https://tanstack.com/start/latest/docs/framework/react/guide/hosting)). Bun's own guide shows the same command ([TanStack Start with Bun](https://bun.com/docs/guides/ecosystem/tanstack-start)) |
| Image | The `bun` target: the same dependencies, built with `NITRO_PRESET=bun`, the variable Nitro reads its preset from ([Nitro, Deploy](https://nitro.build/deploy)), so the two subjects share one `vite.config.ts`. Then `bun run .output/server/index.mjs` on `oven/bun:1.4.5-alpine` |
| Profiles | `default`, as `tanstack-start` |

`web/harness/build.sh` builds its images with the Dockerfile's `bun` target, tagged `web-tanstack-start-bun-<part>`.
