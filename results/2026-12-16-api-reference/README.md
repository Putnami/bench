# 2026-12-16-api-reference

The reference campaign of `api` ([api/SPEC.md](../../api/SPEC.md), spec version 1): Putnami 0.7.0 (`putnami-ts`, six profiles of its ladder) against plain Bun and five frameworks on Bun and on Node.js, on the reference machine ([METHOD.md](../../METHOD.md), section 3).

No maintainer has reviewed a subject yet. Every subject is open to correction ([METHOD.md](../../METHOD.md), section 6).

The harness that ran is not byte for byte the `api/` of commit `2ad27ef`: "Deviations from the method" lists each difference, and shows that it gives the same results.

## What ran

| Item | Value |
|---|---|
| Date | 2026-12-16, 10:36 UTC to 13:28 UTC (the first and the last pass) |
| Machine | Google Cloud `c4-highcpu-32`, `us-central1-a`, Intel Xeon Platinum 8581C, one thread per core, all-core turbo |
| System | `ubuntu-2404-noble-amd64-v20261210`: kernel 7.0.0-1021-gcp, Docker 29.1.3 |
| Database | PostgreSQL 17.12, `postgres@sha256:97fb5337…`, on cores 10-13 |
| Load generators | wrk 4.2.0 from Alpine 3.25.0, oha 1.17.0 |
| Harness | commit `2ad27ef` of this repository, with the deviations below |
| VMs | 5, by `api/harness/reference.sh`: VM `rK` ran round K. `r1` ran every scenario; `r2` and `r3` ran `runtime`, `runtime-quota`, `startup` and `fixed-rate`; `r4` and `r5` ran `runtime`, `runtime-quota` and `startup` |
| Rounds | 5 for `runtime`, `runtime-quota` and `startup` (4 starts each); 3 for `fixed-rate`; 1 for `features` and `conformance` ([api/SPEC.md](../../api/SPEC.md#scenarios)). A result is the median of its rounds, with their minimum and maximum |
| Fixed rates | `health` 14,787/s, `get` 7,612/s, `list` 3,735/s, `post` 4,603/s, `check` 85/s (`rates.json`): half the peak rate of the slowest cell, nestjs `default`, on each route. One reference VM set them before the rounds, from one `runtime` round of every cell |

| Subject | Framework | Runtime | Profiles |
|---|---|---|---|
| `putnami-ts` | `@putnami/application` 0.7.0, CLI 0.7.0 | Bun 1.4.5 | `bare`, `minimal`, `secure`, `logged`, `default`, `observed` |
| `bun` | `Bun.serve`, no framework | Bun 1.4.5 | `default` |
| `elysia` | Elysia 1.4.32 | Bun 1.4.5 | `default` |
| `hono` | Hono 5.0.3 | Bun 1.4.5 | `default` |
| `nestjs` | NestJS 12.7.0 | Node.js 26.15.0 | `default`, `minimal` |
| `express` | Express 5.3.0, pg 8.23.1 | Node.js 26.15.0 | `default`, `minimal` |
| `fastify` | Fastify 5.12.10, pg 8.23.1 | Node.js 26.15.0 | `default`, `minimal` |

`manifest.json` records every image by digest: one image per subject, and one per rung for putnami-ts. Each subject's README gives its other packages and their versions.

## Validity

- **A/A test:** every VM passed. The gap between the medians of A and B is 0.10 % to 1.03 % (limit 3 %). bun `default`, route `get`, 10 passes per VM. `vms.json` and `vms/<vm>/aa.csv` give each VM's test.
- **Passes:** 341, and every one exited 0 (`passes.csv`).
- **Conformance:** 15 of 15 subject and profile cells pass the suites `base` and `titles`: 69 checks each, 0 failures.
- **Invalid:** none (`invalid.csv`).
- **Saturation:** in every `runtime` pass, PostgreSQL uses at most 1.14 of its 4 cores (bun `default`, `list`), and the load generator at most 32 % of its cores (`load/passes.csv`). The service saturates first.

| VM | Gap | Spread | Median |
|---|---|---|---|
| `r1` | 0.10 % | 8.67 % | 18.2 µs |
| `r2` | 0.14 % | 6.63 % | 18.2 µs |
| `r3` | 0.36 % | 9.63 % | 18.2 µs |
| `r4` | 0.87 % | 10.44 % | 19.2 µs |
| `r5` | 1.03 % | 9.93 % | 18.5 µs |

The A/A median of `r4` is 5 % above that of the other VMs. Every cell runs once on every VM, so this offset enters the median of each cell in the same way.

## Headline: the floor pair

The floor pair ([api/SPEC.md](../../api/SPEC.md#pairs)): putnami-ts `bare` and `minimal`; bun, elysia and hono `default`; nestjs, express and fastify `minimal`. `bare` pairs with the stacks that have no async request context, `minimal` with those that have their own request objects. The `default` profiles are in `results.csv` and `summary.md`, and are never compared head to head.

KPI `cpu_per_request`, µs, scenario `runtime`, pinned condition. Median of 5 rounds, and its ratio to bun `default`. `summary.md` gives the minimum and maximum of each median.

| Subject | Profile | Runtime | `health` | `get` | `list` | `post` | `check` |
|---|---|---|---|---|---|---|---|
| putnami-ts | `bare` | Bun | 6.8 (×1.02) | 20.3 (×1.08) | 34.8 (×1.12) | 24.8 (×1.11) | 438.2 (×1.20) |
| putnami-ts | `minimal` | Bun | 7.5 (×1.12) | 19.8 (×1.05) | 35.0 (×1.13) | 24.6 (×1.10) | 435.3 (×1.19) |
| bun | `default` | Bun | 6.7 | 18.8 | 30.9 | 22.4 | 365.0 |
| elysia | `default` | Bun | 7.2 (×1.07) | 18.9 (×1.00) | 36.4 (×1.17) | 24.1 (×1.08) | 435.2 (×1.19) |
| hono | `default` | Bun | 7.5 (×1.12) | 21.3 (×1.13) | 35.8 (×1.16) | 26.7 (×1.20) | 396.6 (×1.09) |
| nestjs | `minimal` | Node.js | 29.6 (×4.43) | 60.8 (×3.23) | 128.6 (×4.16) | 85.0 (×3.80) | 5813.6 (×15.93) |
| express | `minimal` | Node.js | 17.4 (×2.60) | 38.4 (×2.04) | 77.2 (×2.49) | 48.3 (×2.16) | 503.8 (×1.38) |
| fastify | `minimal` | Node.js | 11.2 (×1.68) | 32.5 (×1.73) | 73.3 (×2.37) | 38.8 (×1.74) | 376.6 (×1.03) |

- **On Bun:** putnami-ts, elysia and hono use 1.00 to 1.20 times the CPU time of plain Bun on every route.
- **On Node.js:** fastify `minimal` uses 1.68 to 2.37 times that of plain Bun on the four small routes, express `minimal` 2.04 to 2.60 times, nestjs `minimal` 3.23 to 4.43 times.
- **On `check`**, the CPU-bound route: fastify `minimal` uses 1.03 times, hono 1.09 times, putnami-ts and elysia 1.19 to 1.20 times, nestjs `minimal` 15.93 times.

## The ladder

putnami-ts, each rung against the rung below ([api/SPEC.md](../../api/SPEC.md#ladder)). KPI `cpu_per_request`, µs, scenario `runtime`, pinned condition, median of 5 rounds. Each cell gives the delta from the rung below, and that delta as a share of the `get` request of `bare` (20.3 µs). "Within A/A" marks a delta that is at most the largest A/A gap of the campaign (1.03 %) of the rung below: this campaign does not resolve it.

| Rung | Profile | `health` | `get` | `list` | `post` | `check` |
|---|---|---|---|---|---|---|
| 1 | `bare` | 6.8 | 20.3 | 34.8 | 24.8 | 438.2 |
| 2 | `minimal` | 7.5 (+0.7, +3.4 %) | 19.8 (-0.5, -2.3 %) | 35.0 (within A/A) | 24.6 (within A/A) | 435.3 (within A/A) |
| 3 | `secure` | 7.5 (within A/A) | 21.2 (+1.4, +7.2 %) | 35.0 (within A/A) | 26.0 (+1.4, +6.7 %) | 444.5 (+9.2, +45.4 %) |
| 4 | `logged` | 7.6 (within A/A) | 21.9 (+0.6, +3.0 %) | 36.5 (+1.5, +7.4 %) | 26.0 (within A/A) | 440.4 (within A/A) |
| 5 | `default` | 7.6 (within A/A) | 21.2 (-0.6, -3.0 %) | 35.0 (-1.4, -7.1 %) | 27.2 (+1.2, +6.2 %) | 440.8 (within A/A) |
| 6 | `observed` | 11.4 (+3.8, +18.5 %) | 24.4 (+3.1, +15.4 %) | 39.5 (+4.5, +22.2 %) | 30.8 (+3.5, +17.4 %) | 452.6 (+11.8, +58.3 %) |

Round K runs on VM K, so each round compares two rungs on one VM. The rounds, of 5, in which a rung uses more CPU time than the rung below:

| Rung | `health` | `get` | `list` | `post` | `check` |
|---|---|---|---|---|---|
| `minimal` | 4/5 | 2/5 | 4/5 | 1/5 | 3/5 |
| `secure` | 3/5 | 5/5 | 3/5 | 5/5 | 5/5 |
| `logged` | 3/5 | 3/5 | 4/5 | 3/5 | 0/5 |
| `default` | 2/5 | 3/5 | 1/5 | 5/5 | 2/5 |
| `observed` | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |

- **Telemetry** (`observed` over `default`) is the only layer that 5 of 5 rounds show on every route: +3.1 to +4.5 µs on the four small routes, +11.8 µs on `check`.
- **The protections** (`secure` over `minimal`) show in 5 of 5 rounds on `get`, `post` and `check`: +1.4, +1.4 and +9.2 µs.
- **Content negotiation** (`default` over `logged`) shows in 5 of 5 rounds on `post` only: +1.2 µs.
- **The async request context** (`minimal` over `bare`) and **the request log** (`logged` over `secure`) have no delta that 5 of 5 rounds show.
- **The spread of one cell** over its rounds is 1 % to 17 % (`summary.md`). Read a delta under 1 µs on the four small routes as not resolved.

In one `runtime` pass, `observed` pushes 122 trace batches, 61,641 spans and 31.7 MB to the collector (`raw/putnami-ts/observed/runtime/r1/otlp.json`).

### Pinned against quota

Scenario `runtime-quota`: `--cpus=1` over four cores. KPI `cpu_per_request`, µs, median of 5 rounds, for the two anchors. `summary.md` has every cell.

| Subject | Profile | `health` | `get` | `list` | `post` | `check` |
|---|---|---|---|---|---|---|
| bun | `default` | 6.7 | 18.5 | 31.5 | 23.7 | 361.9 |
| putnami-ts | `minimal` | 6.9 | 20.4 | 35.3 | 26.7 | 439.5 |

### Latency at a fixed rate

KPI `latency_p99`, ms, scenario `fixed-rate`, at the rates of `rates.json`. Median (min-max) of 3 rounds.

| Subject | Profile | `health` | `get` | `list` | `post` | `check` |
|---|---|---|---|---|---|---|
| putnami-ts | `bare` | 0.21 (0.21-0.23) | 0.40 (0.37-0.42) | 0.33 (0.30-0.34) | 1.61 (1.50-1.67) | 0.93 (0.89-1.02) |
| putnami-ts | `minimal` | 0.21 (0.21-0.21) | 0.39 (0.36-0.40) | 0.33 (0.31-0.34) | 1.63 (1.58-1.69) | 0.97 (0.95-0.99) |
| putnami-ts | `secure` | 0.24 (0.23-0.24) | 0.43 (0.42-0.44) | 0.37 (0.32-0.37) | 1.62 (1.60-1.64) | 0.92 (0.89-1.05) |
| putnami-ts | `logged` | 0.25 (0.25-0.26) | 0.46 (0.45-0.47) | 0.37 (0.33-0.37) | 1.60 (1.45-1.68) | 1.12 (0.86-1.14) |
| putnami-ts | `default` | 0.25 (0.25-0.25) | 0.50 (0.48-0.56) | 0.38 (0.32-0.39) | 1.59 (1.55-51.49) | 0.98 (0.84-1.04) |
| putnami-ts | `observed` | 0.41 (0.41-0.42) | 0.60 (0.58-0.61) | 0.50 (0.49-0.50) | 1.87 (1.67-1.96) | 1.01 (1.01-1.03) |
| bun | `default` | 0.21 (0.20-0.21) | 0.31 (0.30-0.31) | 0.28 (0.27-0.29) | 1.60 (1.42-1.62) | 0.82 (0.81-0.85) |
| elysia | `default` | 0.21 (0.21-0.23) | 0.32 (0.32-0.33) | 0.33 (0.33-0.35) | 1.71 (1.47-1.78) | 0.94 (0.93-0.98) |
| hono | `default` | 0.24 (0.23-0.25) | 0.38 (0.38-0.38) | 0.34 (0.32-0.34) | 1.51 (1.40-1.66) | 0.86 (0.81-0.91) |
| nestjs | `minimal` | 15.46 (15.31-15.79) | 19.54 (19.46-19.93) | 21.50 (20.80-22.89) | 21.87 (21.72-25.84) | 25.12 (22.96-35.09) |
| express | `minimal` | 0.51 (0.51-0.54) | 0.62 (0.61-0.65) | 0.63 (0.62-0.66) | 1.71 (1.51-1.72) | 1.06 (1.02-1.08) |
| fastify | `minimal` | 0.33 (0.32-0.35) | 0.51 (0.50-0.53) | 0.60 (0.60-0.61) | 1.79 (1.75-1.84) | 0.91 (0.90-0.94) |

The rates are half the peak rate of nestjs `default`, so nestjs `minimal` runs closest to its own peak, and its p99 is 15 to 25 ms. One round of putnami-ts `default` on `post` has a p99 of 51.49 ms; its median is 1.59 ms.

## Start-up and features

### Start-up

Scenario `startup`: median of the rounds' medians, 5 rounds of 4 starts. Median (min-max).

| Subject | Profile | `start_to_ready` ms | `start_to_first_query` ms | `first_request` ms | `memory_idle` MiB |
|---|---|---|---|---|---|
| bun | `default` | 19.3 (19.1-23.7) | 21.0 (20.8-25.5) | 1.7 (1.6-1.7) | 6.6 (6.2-6.7) |
| hono | `default` | 33.1 (32.8-35.2) | 36.7 (36.5-39.0) | 3.7 (3.5-3.8) | 9.2 (8.7-9.4) |
| putnami-ts | `bare` | 37.7 (35.8-39.5) | 41.2 (39.8-42.9) | 3.6 (2.9-3.8) | 12.8 (12.6-13.2) |
| putnami-ts | `minimal` | 37.4 (35.9-38.1) | 41.3 (39.7-42.1) | 3.9 (3.3-4.3) | 12.7 (12.6-13.1) |
| putnami-ts | `secure` | 38.2 (36.5-39.1) | 42.0 (40.6-42.7) | 3.8 (3.4-4.3) | 13.1 (12.8-13.1) |
| putnami-ts | `logged` | 36.4 (36.2-38.7) | 40.5 (40.0-43.1) | 4.2 (3.4-4.4) | 12.8 (12.7-12.9) |
| putnami-ts | `default` | 37.1 (36.5-38.9) | 41.0 (40.1-42.8) | 3.6 (3.6-4.2) | 12.8 (12.6-13.0) |
| putnami-ts | `observed` | 40.8 (39.6-40.9) | 44.3 (44.2-46.2) | 4.1 (3.5-5.0) | 13.5 (13.4-13.7) |
| elysia | `default` | 55.5 (55.5-64.6) | 63.6 (63.4-73.1) | 8.1 (7.9-8.4) | 12.9 (12.7-13.3) |
| express | `minimal` | 126.7 (124.8-130.4) | 130.7 (128.8-134.5) | 4.0 (3.9-4.1) | 25.8 (25.3-25.8) |
| fastify | `minimal` | 254.1 (252.8-262.0) | 263.0 (261.7-271.4) | 8.9 (8.7-9.3) | 38.9 (38.8-39.1) |
| nestjs | `minimal` | 465.3 (463.0-488.0) | 480.7 (477.9-505.2) | 15.1 (14.8-17.4) | 57.2 (57.1-58.0) |

The `default` profiles of nestjs, express and fastify start within 3 ms of their `minimal` (`summary.md`).

### Features

Scenario `features`: the probes of [api/SPEC.md](../../api/SPEC.md#feature-probes), one round. The five protections are `security_headers`, `origin_check`, `body_limit`, `request_deadline` and `method_handling`.

| Subject | Profile | Protections | `validation_errors` | `request_id` | `request_log` | `telemetry` |
|---|---|---|---|---|---|---|
| putnami-ts | `bare`, `minimal` | 0 of 5 | present | absent | absent | absent |
| putnami-ts | `secure`, `logged`, `default` | 5 of 5 | present | absent | absent | absent |
| putnami-ts | `observed` | 5 of 5 | present | absent | absent | present |
| bun, elysia, hono | `default` | 0 of 5 | present | absent | absent | absent |
| nestjs, express, fastify | `default`, `minimal` | `body_limit` only | present | absent | absent | absent |

putnami-ts `logged` and `default` write no log line for a request that succeeds: the completion record is at `debug`, and the default level is `info` ([api/SPEC.md](../../api/SPEC.md#ladder)). So the probe `request_log` finds it absent.

## Where Putnami loses

1. **The CPU-bound route.** On `check`, putnami-ts `minimal` uses 435.3 µs per request: 1.19 times plain Bun (365.0 µs), and more than hono (396.6 µs) and fastify `minimal` (376.6 µs).
2. **The four small routes.** putnami-ts `minimal` uses 1.05 to 1.13 times the CPU time of plain Bun. On `get`, it uses 19.8 µs against 18.9 µs for elysia.
3. **Telemetry.** `observed` adds 3.1 to 4.5 µs per request on the four small routes: 15 % to 22 % of the `get` request of `bare`. Its p99 on `health` is 0.41 ms, against 0.25 ms for `default`.
4. **Start-up and idle memory.** putnami-ts is ready in 36.4 to 40.8 ms, against 19.3 ms for plain Bun and 33.1 ms for hono. It holds 12.7 to 13.5 MiB idle, against 6.6 MiB and 9.2 MiB.
5. **No request id.** Putnami 0.7.0 sends no request id header in any rung. A request's trace id is in its log records and spans only ([api/SPEC.md](../../api/SPEC.md#ladder), "Left out in 0.7.0").

## Deviations from the method

1. **The campaign's harness differs from the `api/` of commit `2ad27ef`.** The method names the harness by its commit (section 5). The harness that ran is not in this repository. The result files name its commit, `b8bccb96ec41e09c50435ba936bb5ccd11102e87`. The `api/` of `2ad27ef` differs from it as follows:

   | Difference | Effect on the results |
   |---|---|
   | The harness that ran also holds a separate study: 24 files, and 54 lines of `api/harness/results.py` that read that study's output. `2ad27ef` does not have them | None. The campaign does not run that study, and its output directory holds none of it |
   | The harness that ran also holds a script that exports a campaign's rows to a history file outside this repository. `2ad27ef` does not have it | None. That script runs after the campaign, on its results |
   | The conformance checks are at `api/harness/checks/conformance.py`. In the harness that ran, they are in the directory of the study above. The code is the same; the module description differs on 3 lines | None. `api/harness/lib.sh` mounts the same file at the same path in the tools container, `/checks`. In `lib.sh`, the mount source is the only code line that changes |
   | `api/SPEC.md` (5 lines), `api/harness/README.md` (6 lines), and the comments of `build.sh`, `conformance.sh`, `lib.sh` and `tools/features.py` (1 line each) | None. Text and comments only |

   **Replay proof.** `api/harness/results.py` of the harness that ran and that of `2ad27ef` read the same raw output of this campaign. The two output directories are the same: `diff -r` prints nothing.

2. **The harness commit in the result files.** 13 files that hold no measure name the commit of the harness that ran, `b8bccb96ec41e09c50435ba936bb5ccd11102e87`: `manifest.json`, `machine.json`, `vms.json`, and `vms/<vm>/commit.txt` and `vms/<vm>/machine.json` of each VM. That commit is not in this repository. The raw output is published as the VMs wrote it, with no change.
3. **The campaign's id.** The result files name the campaign `2026-12-16-api-0.7-reference`. Its directory is `2026-12-16-api-reference`, the name the results README sets for a reference campaign.
4. **The machine scripts.** The VMs boot the image `ubuntu-2404-noble-amd64-v20261210` by name, and install Docker 29.1.3 from pinned and held package versions. `machines/` of `2ad27ef` pins the same image and the same Docker packages, but does not hold the packages: a later commit adds the hold (`apt-mark hold`). `machine.json` and `vms/<vm>/machine.json` record the image and the Docker packages that ran; `manifest.json` records the kernel and Docker. The kernel is 7.0.0-1021-gcp on all 5 VMs.
5. **Round 4 ran after the others.** The zone refused the first creation of VM `r4` because it had no C4 capacity. `r4` then ran round 4 alone, from the same commit and with the same command. Its first pass starts at 12:09 UTC. `merge.py`, then `results.py`, then ran on the 5 outputs, as `reference.sh` runs them.
6. **wrk has no version in the manifest.** wrk prints no version number, so the manifest records its banner. It comes from the Alpine 3.25.0 package `wrk=4.2.0-r4` of the tools image (`api/harness/tools/Dockerfile`).
7. **The run logs and the calibration output are not here.** The logs hold the operator's account paths and no measure. `passes.csv` gives each pass, its duration and its exit status. `rates.json` gives the rates the calibration set.

## Files

| File | Content |
|---|---|
| `manifest.json` | The campaign's definition, every image's versions and digest, each VM and its A/A test, the fixed rates |
| `results.csv` | Every result, long format ([results/README.md](../README.md)) |
| `summary.md` | Every KPI of every subject and profile, as `api/harness/results.py` writes it |
| `invalid.csv` | The invalid passes and their cause |
| `passes.csv` | Every pass: VM, kind, subject, profile, condition, round, start, duration, exit status |
| `machine.txt`, `machine.json` | The machine as the first VM read it; `vms/<vm>/` has each VM's |
| `vms.json`, `vms/<vm>/` | Each VM's rounds, scenarios and A/A test: `aa.csv`, `aa.json` and its raw output `raw-aa/` |
| `rates.json` | The fixed rates |
| `images/` | Each image: digest, size, build time, versions |
| `load/` | Host load, the load generator's CPU and PostgreSQL's cores, per pass |
| `raw/<subject>/<profile>/<scenario>/r<round>/` | The raw output of every tool, and each service's log, untouched |
