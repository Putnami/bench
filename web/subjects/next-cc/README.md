# next-cc

Part B of the `web` workload ([web/SPEC.md](../../SPEC.md)) on Next.js with Cache Components (`cacheComponents: true`): the Next.js 16 cache model, next to the classic one of the `next` subject. Part A has no cache, so it is the `next` subject's.

| Item | Value |
|---|---|
| Framework | `next` 16.5.2; React from the canary Next.js vendors for the App Router |
| Runtime | Subject `next-cc`: Node.js 24.24.0 (`node:24.24.0-alpine`), the runtime the Next.js deployment docs present first. Subject `next-cc-bun`: built with npm on Node.js 24.24.0, run on Bun 1.4.5 (`oven/bun:1.4.5-alpine`), for a campaign on Bun ([On Bun](#on-bun)). Its label in a result: Node.js/npm build, Bun runtime |
| Parts | B ([cache/](cache/README.md)); C on `/user/cached` only |
| Variants | `/isr/short` and `/isr/page`, two other ways to cache `/isr` ([web/SPEC.md](../../SPEC.md#variants-of-a-page)) |
| Reviewer | none yet |
| Review request | [vercel/next.js#103063](https://github.com/vercel/next.js/discussions/103063), opened on 2026-12-08 |

## Profiles

| Profile | What changes |
|---|---|
| `default` | The documented standalone deployment, `cacheComponents: true` |
| `minimal` | Its own image, built with `PROFILE=minimal` ([profiles/minimal.build](profiles/minimal.build)): `next.config.ts` sets `generateEtags: false`, `poweredByHeader: false` and `compress: false`. The floor-pair side ([web/SPEC.md](../../SPEC.md#pairs)) |

## Pairs

- **Floor-pair side:** `minimal` ([web/SPEC.md](../../SPEC.md#pairs)).
- **Work the other side may not do:** none.
- **Hydration payload:** the React Server Components payload. Kept as shipped; part C and the parity record report its bytes.

## Images

`web/harness/build.sh` builds `web-next-cc-cache` on the bench machine. The `minimal` profile adds one image, built with `--build-arg PROFILE=minimal` and tagged with a `-minimal` suffix (`web-next-cc-cache-minimal`).

## On Bun

The subject `next-cc-bun` runs this subject on Bun, for a campaign on Bun ([METHOD.md](../../../METHOD.md), section 2). It has the same sources, lockfile and profiles; only the runtime, and the build where the docs followed set one for Bun, differ.

| Item | Value |
|---|---|
| Docs followed | The Next.js deployment page lists Bun among its verified adapters ([Deploying](https://nextjs.org/docs/app/getting-started/deploying)). The official Docker example has a Bun image that copies the standalone output and starts `bun server.js` ([examples/with-docker](https://github.com/vercel/next.js/tree/canary/examples/with-docker), `Dockerfile.bun`) |
| Image | The Dockerfile's `bun` target: the build stage of `next-cc`, from its lockfile, then `bun server.js` on `oven/bun:1.4.5-alpine`. The example installs and builds with Bun; this image keeps the build of `next-cc`, so the runtime is the only difference |
| Profiles | The same as `next-cc`: `minimal` adds one image per part, built with `--build-arg PROFILE=minimal` |
| Not used | The Bun adapter of Next.js ([nextjs/adapter-bun](https://github.com/nextjs/adapter-bun)): it has no release on npm, and the bench runs released versions only |
| Cache Components | No Next.js or Bun page covers Cache Components on Bun. The subject passes parity there, and the cache-behavior scenario measures its cache |

`web/harness/build.sh` builds its images with the Dockerfile's `bun` target, tagged `web-next-cc-bun-<part>`.
