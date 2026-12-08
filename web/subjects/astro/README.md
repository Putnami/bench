# astro

The `web` workload ([web/SPEC.md](../../SPEC.md)) on Astro with the React integration and the Node.js adapter in standalone mode.

| Item | Value |
|---|---|
| Framework | `astro` 7.4.14, `@astrojs/node` 11.1.15, `@astrojs/react` 7.1.9; `react`, `react-dom` 19.3.1 |
| Runtime | Subject `astro`: Node.js 24.23.0 (`node:24.23.0-alpine`). Subject `astro-bun`: Bun 1.4.5 (`oven/bun:1.4.5-alpine`), for a campaign on Bun ([On Bun](#on-bun)) |
| Parts | A ([render/](render/README.md)), B ([cache/](cache/README.md)), C (in the images of A and B) |
| Reviewer | none yet |
| Review request | [withastro/community-support#18](https://github.com/withastro/community-support/discussions/18), opened on 2026-12-08 |

## Profiles

| Profile | What changes |
|---|---|
| `default` | Astro's Docker recipe for server output; part B adds the route cache with its memory provider (`cache: { provider: memoryCache() }`) |

## Pairs

- **Floor-pair side:** `default`: no compression, no `X-Powered-By`, no request log, no ETag on rendered pages ([web/SPEC.md](../../SPEC.md#pairs)).
- **Work the other side may not do:** a weak `ETag` and `Last-Modified` on pre-rendered pages (part B), from `send`; the Node adapter has no option for them.
- **Hydration payload:** none in part A; the part B counter is a React island (`client:load`). Kept as shipped; part C and the parity record report its bytes.

## Images

`web/harness/build.sh` builds `web-astro-render` and `web-astro-cache` on the bench machine, for its CPU architecture.

## On Bun

The subject `astro-bun` runs this subject on Bun, for a campaign on Bun ([METHOD.md](../../../METHOD.md), section 2). It has the same sources, lockfile and profiles; only the runtime, and the build where the docs followed set one for Bun, differ.

| Item | Value |
|---|---|
| Docs followed | None for a production server: Astro's Bun recipe covers development, build and preview ([Use Bun with Astro](https://docs.astro.build/en/recipes/bun/)), the Node adapter starts with `node ./dist/server/entry.mjs` ([@astrojs/node](https://docs.astro.build/en/guides/integrations-guide/node/)), and Bun's guide covers the development server ([Astro with Bun](https://bun.com/docs/guides/ecosystem/astro)). So the image starts the Node adapter's standalone server with Bun |
| Image | The `bun` target: the same build and production dependencies, then `bun ./dist/server/entry.mjs` on `oven/bun:1.4.5-alpine` |
| Profiles | `default`, as `astro` |
| Not used | The community Bun adapters, which Astro's documentation does not show |

`web/harness/build.sh` builds its images with the Dockerfile's `bun` target, tagged `web-astro-bun-<part>`.
