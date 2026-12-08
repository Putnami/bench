# react-router

The `web` workload ([web/SPEC.md](../../SPEC.md)) on React Router in framework mode, served by `react-router-serve`.

| Item | Value |
|---|---|
| Framework | `react-router`, `@react-router/node`, `@react-router/serve` 8.5.3; `react`, `react-dom` 19.3.1 |
| Runtime | Subject `react-router`: Node.js 24.23.0 (`node:24.23.0-alpine`). Subject `react-router-bun`: Bun 1.4.5 (`oven/bun:1.4.5-alpine`), for a campaign on Bun ([On Bun](#on-bun)) |
| Parts | A ([render/](render/README.md)), B ([cache/](cache/README.md)), C (in the images of A and B) |
| Reviewer | none yet |
| Review request | [remix-run/react-router#15888](https://github.com/remix-run/react-router/discussions/15888), opened on 2026-12-08 |

## Profiles

| Profile | What changes |
|---|---|
| `default` | The official template's server, no option added |
| `minimal` | Its own image, the Dockerfile's `minimal` target ([profiles/minimal.build](profiles/minimal.build)): `server.js`, the production branch of the official custom server template (`node-custom-server`) with the request handler and static mounts of `react-router-serve`. Not in it: the request log (`morgan`), the compression, and the `ETag` of files in `build/client` (`express.static` `etag: false`). `react-router-serve` has no option for any of them. The floor-pair side ([web/SPEC.md](../../SPEC.md#pairs)) |

## Pairs

- **Floor-pair side:** `minimal` ([web/SPEC.md](../../SPEC.md#pairs)).
- **Work the other side may not do:** none.
- **Hydration payload:** full-page hydration, the loader data inlined as a turbo-stream. Kept as shipped; part C and the parity record report its bytes.

## Images

`web/harness/build.sh` builds `web-react-router-render` and `web-react-router-cache` on the bench machine, for its CPU architecture. The `minimal` profile adds `web-react-router-render-minimal` and `web-react-router-cache-minimal`, built with `--target minimal`.

## On Bun

The subject `react-router-bun` runs this subject on Bun, for a campaign on Bun ([METHOD.md](../../../METHOD.md), section 2). It has the same sources, lockfile and profiles; only the runtime, and the build where the docs followed set one for Bun, differ.

| Item | Value |
|---|---|
| Docs followed | None: React Router documents no deployment on Bun ([Deploying](https://reactrouter.com/start/framework/deploying)), and Bun has no guide for it. So the image starts this subject's servers with Bun |
| Image | The `bun` target: the template's build and production dependencies, then `bun ./node_modules/.bin/react-router-serve ./build/server/index.js` on `oven/bun:1.4.5-alpine`. The `minimal-bun` target, for the `minimal` profile: `bun server.js` |
| Profiles | The same as `react-router`: [profiles/minimal.build](profiles/minimal.build) names the `minimal` target, and `build.sh` builds `minimal-bun` for this subject |
| Server rendering | The default `entry.server` renders with `renderToPipeableStream`, React's API for Node.js streams, which Bun runs through its Node.js compatibility |

`web/harness/build.sh` builds its images with the Dockerfile's `bun` target, tagged `web-react-router-bun-<part>`.
