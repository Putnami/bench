# 2026-12-07-web-reference

The reference campaign of `web` ([web/SPEC.md](../../web/SPEC.md), spec version 1): `@putnami/web` 0.6.2 against eight subjects of six server-rendering frameworks (Next.js has three) and two React floors, on the reference machine ([METHOD.md](../../METHOD.md), section 3).

No maintainer has reviewed a subject yet. Every subject is open to correction ([METHOD.md](../../METHOD.md), section 6).

## What ran

| Item | Value |
|---|---|
| Date | 2026-12-07, 14:21 UTC to 16:42 UTC |
| Machine | Google Cloud `c4-highcpu-32`, `us-central1-a`, Intel Xeon Platinum 8581C, one thread per core, all-core turbo |
| System | Ubuntu 24.04.5 LTS, kernel 7.0.0-1021-gcp, Docker 29.1.3 |
| Load generators | wrk from Alpine 3.22, oha 1.16.0 |
| Browser | Chromium 159.0.8154.6 |
| Harness | tag `2026-12-07-web` of this repository, run without `--runtime`: the option and the Bun stage of each Dockerfile do not change this campaign's runs |
| VMs | 5, by `web/harness/reference.sh`: VM `rK` ran round K. `r1` to `r3` ran every scenario; `r4` and `r5` ran `runtime`, `runtime-quota` and `startup`, the scenarios with 5 rounds |
| Rounds | 5 for `runtime`, `runtime-quota` and `startup`; 3 for `fixed-rate`, `timing`, `browser` and `cache-behavior` ([web/SPEC.md](../../web/SPEC.md#scenarios)). A result is the median of its rounds, with their minimum and maximum |
| Fixed rates | `render:/` 284/s, `render:/table/1000` 18/s, `cache:/static` 89/s (`rates.json`) |

| Subject | Framework | Runtime | Profiles |
|---|---|---|---|
| `putnami-web` | `@putnami/web` 0.6.2, CLI 0.6.2 | Bun 1.4.5 | `default`, `minimal`, `bare` |
| `react-floor` | React 19.3.1, no framework | Bun 1.4.5 | `default` |
| `react-floor-node` | React 19.3.1, no framework | Node.js 24.23.0 | `default` |
| `astro` | Astro 7.4.14 | Node.js 24.23.0 | `default` |
| `tanstack-start` | TanStack Start 1.170.1 | Node.js 24.23.0 | `default` |
| `waku` | Waku 1.0.0-rc.5 | Node.js 24.23.0 | `default` |
| `next` | Next.js 16.5.0, App Router | Node.js 24.23.0 | `default`, `minimal` |
| `next-cc` | Next.js 16.5.0, Cache Components, part B only | Node.js 24.23.0 | `default`, `minimal` |
| `next-pages` | Next.js 16.5.0, Pages Router | Node.js 24.23.0 | `default`, `minimal` |
| `react-router` | React Router 8.5.3 | Node.js 24.23.0 | `default`, `minimal` |
| `vike` | Vike 0.4.271 | Node.js 24.23.0 | `default`, `minimal` |

`manifest.json` records every image by digest.

## Validity

- **A/A test:** every VM passed. The gap between the medians of A and B is 0.05 % to 1.27 % (limit 3 %). `vms.json` and `vms/<vm>/aa.csv` give each VM's test.
- **Passes:** 504, and every one exited 0 (`passes.csv`).
- **Parity:** 34 of 34 subject, profile and part cells pass.
- **Invalid:** 5 passes, all Vike `/stream` in `runtime` (`invalid.csv`, deviation 1).

| VM | Gap | Spread |
|---|---|---|
| `r1` | 0.05 % | 5.91 % |
| `r2` | 1.06 % | 4.76 % |
| `r3` | 0.59 % | 5.72 % |
| `r4` | 1.27 % | 5.97 % |
| `r5` | 0.12 % | 4.84 % |

## Headline: the floor pair

The floor pair ([web/SPEC.md](../../web/SPEC.md#pairs)): putnami-web, next, next-pages, next-cc, react-router and vike `minimal`; the other subjects `default`. The other profiles are in `results.csv` and `summary.md`, and are never compared head to head.

### Part A: a render on each request

KPI `cpu_per_request`, µs, scenario `runtime`, pinned condition. Median (min-max) of 5 rounds.

| Subject | Profile | `/` | `/table/100` | `/table/1000` | `/nested/a/b/c` | `/stream` |
|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 71 (68-73) | 337 (328-359) | 2057 (1991-2114) | 112 (111-114) | 190 (176-206) |
| react-floor | `default` | 28 (28-29) | 224 (223-225) | 1958 (1942-1981) | 46 (46-48) | 88 (88-93) |
| react-floor-node | `default` | 44 (43-47) | 278 (251-289) | 2363 (2206-2482) | 60 (59-62) | 110 (102-139) |
| astro | `default` | 272 (256-283) | 800 (763-888) | 2636 (2617-2831) | 511 (494-665) | 359 (337-419) |
| tanstack-start | `default` | 401 (392-477) | 809 (769-1000) | 3523 (3446-5174) | 500 (479-611) | 527 (511-694) |
| waku | `default` | 817 (773-933) | 2737 (2580-3027) | 22771 (21981-24362) | 986 (912-1093) | 1419 (1370-1524) |
| next | `minimal` | 1752 (1688-1875) | 4624 (4296-4755) | 29079 (25779-29769) | 2306 (2155-2369) | 2151 (2101-2367) |
| next-pages | `minimal` | 682 (663-719) | 1223 (1166-1261) | 4528 (4464-4589) | 730 (709-746) | 586 (582-635) |
| react-router | `minimal` | 650 (609-668) | 1367 (1309-1448) | 6412 (6061-6481) | 749 (713-769) | 854 (813-870) |
| vike | `minimal` | 753 (738-794) | 1318 (1274-1392) | 5244 (5125-5312) | 806 (777-824) | invalid |

### Part B: the framework's own cache

KPI `cpu_per_request`, µs, scenario `runtime`, pinned condition. Median (min-max) of 5 rounds.

| Subject | Profile | `/` | `/static` | `/isr` | `/tagged` | `/user/cached` | `/user/live` |
|---|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 18 (18-19) | 30 (30-31) | 47 (46-47) | 29 (29-30) | 24 (23-25) | 364 (340-405) |
| react-floor | `default` | 9 (8-9) | 20 (19-20) | 20 (20-21) | 20 (20-20) | 13 (12-14) | 210 (209-214) |
| react-floor-node | `default` | 14 (13-14) | 80 (77-83) | 80 (78-83) | 79 (78-85) | 20 (19-21) | 345 (316-353) |
| astro | `default` | 77 (76-80) | 138 (136-149) | 343 (335-382) | 324 (317-346) | 750 (737-1149) | 730 (710-1106) |
| tanstack-start | `default` | 397 (386-412) | 3817 (3806-4036) | 3923 (3906-4162) | 3790 (3775-4033) | 802 (789-846) | 778 (774-822) |
| waku | `default` | 152 (148-158) | 625 (554-637) | 27197 (27082-29011) | 25595 (24899-27294) | 3557 (3487-3867) | 3251 (3204-3531) |
| next | `minimal` | 217 (208-219) | 815 (801-855) | 835 (798-856) | 807 (789-834) | 5522 (5194-5863) | 4988 (4824-5485) |
| next-cc | `minimal` | 225 (212-231) | 835 (805-861) | 36326 (32826-39413) | 857 (805-873) | 7806 (7111-8548) | 6186 (5455-6776) |
| next-pages | `minimal` | 131 (126-134) | 399 (391-402) | 399 (392-409) | 397 (385-404) | 1138 (1093-1195) | 1084 (1050-1153) |
| react-router | `minimal` | 83 (81-87) | 5617 (5375-5732) | 6508 (6111-6529) | 6478 (6154-6653) | 1429 (1324-1474) | 1376 (1269-1420) |
| vike | `minimal` | 222 (215-229) | 391 (371-401) | 7224 (7220-7647) | 7186 (7006-7474) | 1728 (1690-1829) | 1620 (1595-1708) |

`next-cc` `/isr` costs 36.3 ms of CPU time per request, because Next.js renders the page from its component cache on each hit. It agrees with `next` `/table/1000` in part A, 29.1 ms.

### The runtime's share

putnami-web and react-floor run on Bun; the other subjects run on Node.js ([web/SPEC.md](../../web/SPEC.md#pairs)). The two floors serve the same pages, so their ratio is the runtime's share.

| Page | react-floor (Bun) | react-floor-node (Node.js) | Node.js / Bun |
|---|---|---|---|
| A `/` | 28 | 44 | 1.57 |
| A `/table/1000` | 1958 | 2363 | 1.21 |
| B `/static` | 20 | 80 | 4.05 |
| B `/user/live` | 210 | 345 | 1.64 |

Each framework's cost over the floor of its own runtime, part A, µs (median of the framework minus median of the floor):

| Subject | Floor | `/` | `/table/100` | `/table/1000` | `/nested/a/b/c` | `/stream` |
|---|---|---|---|---|---|---|
| putnami-web `minimal` | react-floor | 43 | 112 | 99 | 65 | 102 |
| astro | react-floor-node | 228 | 522 | 273 | 451 | 249 |
| tanstack-start | react-floor-node | 356 | 530 | 1160 | 439 | 417 |
| next-pages `minimal` | react-floor-node | 637 | 944 | 2165 | 669 | 476 |
| react-router `minimal` | react-floor-node | 605 | 1088 | 4049 | 689 | 744 |
| vike `minimal` | react-floor-node | 709 | 1040 | 2881 | 745 | invalid |
| waku | react-floor-node | 773 | 2459 | 20408 | 926 | 1309 |
| next `minimal` | react-floor-node | 1708 | 4346 | 26716 | 2246 | 2040 |

On `/table/1000`, putnami-web `minimal` uses 22 % less CPU time than astro (2057 against 2636 µs). On its own runtime, putnami-web costs 99 µs over its floor there, and astro 273 µs.

### The price of the defaults

KPI `cpu_per_request`, µs, scenario `runtime`, representative pages: the difference of the medians of two profiles of one subject.

| Subject | Profiles | A `/` | A `/table/1000` | B `/static` | B `/user/live` |
|---|---|---|---|---|---|
| putnami-web | `default` − `minimal` | +19 | +114 | +7 | +51 |
| putnami-web | `minimal` − `bare` | +3 | -35 | +1 | -14 |
| next | `default` − `minimal` | +141 | -1038 | +715 | +93 |
| next-cc | `default` − `minimal` | | | +717 | -53 |
| next-pages | `default` − `minimal` | +91 | +482 | +315 | +204 |
| react-router | `default` − `minimal` | +120 | +237 | +101 | +144 |
| vike | `default` − `minimal` | +21 | +293 | +42 | +166 |

A difference smaller than the range of its two medians (`summary.md`) is noise.

### Pinned against quota

Scenario `runtime-quota`: `--cpus=1` over four cores, the anchors only. KPI `cpu_per_request`, µs, median (min-max) of 5 rounds.

| Subject | Profile | A `/` pinned | A `/` quota | A `/table/1000` pinned | A `/table/1000` quota |
|---|---|---|---|---|---|
| putnami-web | `minimal` | 71 (68-73) | 70 (69-73) | 2057 (1991-2114) | 2123 (2066-2204) |
| react-floor | `default` | 28 (28-29) | 29 (28-30) | 1958 (1942-1981) | 1985 (1962-2035) |

### Latency at a fixed rate

KPI `latency_p99`, ms, scenario `fixed-rate`. Each page runs at half the slowest subject's peak rate (`rates.json`). Median (min-max) of 3 rounds.

| Subject | Profile | A `/` | A `/table/1000` | B `/static` |
|---|---|---|---|---|
| putnami-web | `minimal` | 0.39 (0.30-0.39) | 3.96 (2.90-4.43) | 0.54 (0.53-0.57) |
| react-floor | `default` | 0.13 (0.11-0.13) | 2.99 (2.90-3.00) | 0.49 (0.49-0.51) |
| react-floor-node | `default` | 0.12 (0.11-0.12) | 5.91 (5.89-5.93) | 0.60 (0.60-0.67) |
| astro | `default` | 3.51 (2.13-3.52) | 8.60 (8.26-8.90) | 1.43 (1.16-2.04) |
| tanstack-start | `default` | 4.78 (4.49-5.13) | 7.43 (7.35-11.25) | 39.34 (36.75-40.68) |
| waku | `default` | 5.16 (5.11-5.78) | 32.30 (32.22-33.70) | 15.34 (12.15-15.45) |
| next | `minimal` | 55.76 (49.10-59.62) | 48.10 (47.53-51.74) | 4.40 (3.52-4.41) |
| next-cc | `minimal` | - | - | 4.42 (3.84-4.42) |
| next-pages | `minimal` | 14.38 (10.06-15.19) | 9.38 (8.89-10.52) | 3.85 (2.83-4.00) |
| react-router | `minimal` | 9.39 (8.56-13.54) | 13.85 (12.14-15.56) | 58.54 (51.57-59.74) |
| vike | `minimal` | 13.63 (13.43-16.00) | 16.21 (14.56-16.25) | 13.20 (11.70-15.96) |

### Start-up and the browser

Scenarios `startup` (median of the rounds' medians, 5 rounds) and `browser` (part C, 3 rounds). Median (min-max).

| Subject | Profile | `start_to_ready` ms | `memory_idle` MiB | `lcp` ms, A `/` | `lcp` ms, B `/static` | `client_js_bytes` KiB gzip, A `/` |
|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 25.6 (23.1-26.5) | 14.1 (13.9-14.6) | 44 (44-48) | 160 (152-164) | 108.3 |
| react-floor | `default` | 44.7 (44.5-44.9) | 10.3 (10.1-10.6) | 48 (44-48) | 160 (156-164) | 65.2 |
| react-floor-node | `default` | 91.5 (89.9-93.1) | 21.2 (21.1-21.5) | 44 (40-44) | 156 (156-160) | 65.2 |
| astro | `default` | 180.8 (177.6-182.6) | 30.9 (30.7-31.1) | 44 (44-44) | 168 (164-172) | 0.0 |
| tanstack-start | `default` | 123.4 (120.8-127.7) | 25.4 (25.3-25.6) | 52 (52-52) | 208 (204-212) | 107.3 |
| waku | `default` | 107.6 (106.4-108.8) | 26.8 (26.7-26.9) | 56 (52-60) | 184 (176-184) | 85.2 |
| next | `minimal` | 434.5 (431.9-438.4) | 48.8 (48.8-49.2) | 64 (60-68) | 184 (176-192) | 133.5 |
| next-cc | `minimal` | 462.8 (458.0-466.6) | 48.6 (48.5-48.7) | - | 180 (176-188) | - |
| next-pages | `minimal` | 396.3 (393.5-399.0) | 42.5 (42.3-42.7) | 52 (52-56) | 172 (172-176) | 116.0 |
| react-router | `minimal` | 239.1 (236.7-239.2) | 34.8 (34.5-35.0) | 68 (64-68) | 216 (212-216) | 112.5 |
| vike | `minimal` | 266.9 (263.1-269.9) | 49.1 (48.9-49.2) | 56 (52-56) | 176 (168-176) | 95.5 |

Compare the pages of one class at a time ([web/SPEC.md](../../web/SPEC.md#page-classes)). A `/` is a per-request page: astro ships no client script there, every other subject hydrates it. B `/static` is an interactive page, which every subject hydrates.

### The framework's cache

Scenario `cache-behavior`, last round.

| Subject | Profile | `304` on B `/`, `/static`, `/isr`, `/tagged` | Rebuilt by | First `GET` after a publish, ms | Rebuild CPU, µs | 64 readers: rebuild equivalents |
|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 4 of 4 | first `GET` | 24.79 | 5832 | 1.26 |
| astro | `default` | 2 of 4 | first `GET` | 23.96 | 3882 | 46.45 |
| waku | `default` | 0 of 4 | first `GET` | 56.93 | 8556 | 26.87 |
| next | `minimal` | 0 of 4 | first `GET` | 101.38 | 82766 | 1.11 |
| next-cc | `minimal` | 0 of 4 | first `GET` | 190.96 | 166920 | 0.84 |
| next-pages | `minimal` | 0 of 4 | `POST` | 1.26 | 9222 | 1.87 |

The rebuild equivalents are about 1 when the framework rebuilds once for all readers, and up to 64 when it rebuilds once per reader ([web/SPEC.md](../../web/SPEC.md)). react-router, tanstack-start and vike render `/tagged` on each request (`/isr` is 25 to 27 ms old): they have no rebuild to share, so the table leaves them out. `summary.md` has every profile, and `default` sends `304` on the pages of next, next-cc and next-pages.

## Where Putnami loses

1. **Client JavaScript.** putnami-web sends 108.3 KiB gzip of JavaScript on A `/`, 43.1 KiB more than react-floor, which hydrates the same page. It is fifth of the eight framework subjects that serve that page: astro sends 0, waku 85.2, vike 95.5 and tanstack-start 107.3.
2. **The framework's own cost.** On A `/`, putnami-web `minimal` uses 71 µs per request against 28 µs for React alone on Bun: 43 µs of framework, 2.5 times the floor. Its peak rate there is 14,073 requests/s against 35,382. On B `/user/live`, it uses 364 µs against 210 µs.
3. **Memory under load.** putnami-web `minimal` holds 90 MiB on A `/table/1000` against 66 MiB for react-floor, and 124 MiB on B `/user/live` against 53 MiB (KPI `memory_under_load`, scenario `runtime`).
4. **Uncompressed HTML.** putnami-web sends its HTML uncompressed in every profile: 53,944 bytes on B `/static`, which gzip makes 7,830. In `default`, next and next-pages send their HTML gzipped, react-router and vike with Brotli: on the same page, next sends 29,402 bytes for 247,211 of HTML (parity probe, `parity/`).
5. **The rebuild after a publish.** putnami-web rebuilds `/tagged` once for 64 readers, but the rebuild costs 5832 µs of CPU time, against 3882 µs for astro and 3316 µs for react-floor.

## Deviations from the method

1. **Vike `/stream` is invalid under load.** In `runtime`, every sampled body has the wrong shape: 5 passes, 5 rounds. The answer has status `200` and the Suspense fallback, `<p>Loading</p>`, without the 50 entries.
   - **Cause:** react-streaming 0.4.28, the latest release, counts suspended renders across the whole process. After 1,000 renders in 30 s, about 33 requests/s, its `useAsync` throws "Infinite loop detected", and React sends the fallback for the client to render. An image built from the same subject, with that check removed, sends no body of the wrong shape under the same load.
   - Vike `/stream` is valid in `timing`, one request at a time: last byte at 21.99 ms (21.97-22.04).
2. **wrk has no version in the manifest.** wrk prints no version number, so the manifest records its banner. It comes from the Alpine 3.22 package of the tools image (`web/harness/tools/Dockerfile`).
3. **The VMs' run logs are not here.** They hold the operator's account paths and no measure. `passes.csv` gives each pass, its duration and its exit status.

## Files

| File | Content |
|---|---|
| `manifest.json` | The campaign's definition, every image's versions and digest, each VM and its A/A test, the fixed rates |
| `results.csv` | Every result, long format ([results/README.md](../README.md)) |
| `summary.md` | Every KPI of every subject and profile, as `web/harness/results.py` writes it |
| `invalid.csv` | The invalid passes and their cause |
| `passes.csv` | Every pass: VM, kind, subject, profile, condition, round, start, duration, exit status |
| `machine.txt`, `machine.json` | The machine as the first VM read it; `vms/<vm>/` has each VM's |
| `vms.json`, `vms/<vm>/` | Each VM's rounds, scenarios and A/A test: `aa.csv`, `aa.json` and its raw output `raw-aa/` |
| `rates.json` | The fixed rates |
| `images/` | Each image: digest, size, build time, versions |
| `parity/` | The parity check of each subject, profile and part |
| `load/` | Host load and the load generator's CPU, per pass |
| `raw/<subject>/<profile>/<scenario>/r<round>/` | The raw output of every tool, and each service's log, untouched |
