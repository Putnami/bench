# 2026-12-16-web-reference

The reference campaign of `web` ([web/SPEC.md](../../web/SPEC.md), spec version 1): `@putnami/web` 0.7.0 against eight subjects of six server-rendering frameworks (Next.js has three) and two React floors, on the reference machine ([METHOD.md](../../METHOD.md), section 3).

No maintainer has reviewed a subject yet. Every subject is open to correction ([METHOD.md](../../METHOD.md), section 6).

## What ran

| Item | Value |
|---|---|
| Date | 2026-12-16, 08:09 UTC to 10:29 UTC |
| Machine | Google Cloud `c4-highcpu-32`, `us-central1-a`, Intel Xeon Platinum 8581C, one thread per core, all-core turbo |
| System | `ubuntu-2404-noble-amd64-v20261210`: Ubuntu 24.04.5 LTS, kernel 7.0.0-1021-gcp, Docker 29.1.3 |
| Load generators | wrk 4.2.0 from Alpine 3.22, oha 1.17.0 |
| Browser | Chromium 159.0.8154.6 |
| Harness | commit `5d4f791` of this repository, run without `--runtime` |
| VMs | 5, by `web/harness/reference.sh`: VM `rK` ran round K. `r1` to `r3` ran every scenario; `r4` and `r5` ran `runtime`, `runtime-quota` and `startup`, the scenarios with 5 rounds |
| Rounds | 5 for `runtime`, `runtime-quota` and `startup`; 3 for `fixed-rate`, `timing`, `browser` and `cache-behavior` ([web/SPEC.md](../../web/SPEC.md#scenarios)). A result is the median of its rounds, with their minimum and maximum |
| Fixed rates | `render:/` 275/s, `render:/table/1000` 18/s, `cache:/static` 88/s (`rates.json`), set on a reference VM before the rounds ([web/harness/README.md](../../web/harness/README.md#fixed-rates)): half the median peak rate of next `default` on `/` and next `minimal` on `/table/1000`, and of react-router `default` on B `/static` |

| Subject | Framework | Runtime | Profiles |
|---|---|---|---|
| `putnami-web` | `@putnami/web` 0.7.0, CLI 0.7.0 | Bun 1.4.5 | `default`, `minimal`, `bare` |
| `react-floor` | React 19.3.1, no framework | Bun 1.4.5 | `default` |
| `react-floor-node` | React 19.3.1, no framework | Node.js 24.24.0 | `default` |
| `astro` | Astro 7.5.2 | Node.js 24.24.0 | `default` |
| `tanstack-start` | TanStack Start 1.170.1 | Node.js 24.24.0 | `default` |
| `waku` | Waku 1.0.0-rc.6 | Node.js 24.24.0 | `default` |
| `next` | Next.js 16.5.2, App Router | Node.js 24.24.0 | `default`, `minimal` |
| `next-cc` | Next.js 16.5.2, Cache Components, part B only | Node.js 24.24.0 | `default`, `minimal` |
| `next-pages` | Next.js 16.5.2, Pages Router | Node.js 24.24.0 | `default`, `minimal` |
| `react-router` | React Router 8.5.4 | Node.js 24.24.0 | `default`, `minimal` |
| `vike` | Vike 0.5.1 | Node.js 24.24.0 | `default`, `minimal` |

`manifest.json` records every image by digest. Each subject's README gives its other packages and their versions.

## Validity

- **A/A test:** every VM passed. The gap between the medians of A and B is 0.06 % to 0.74 % (limit 3 %). `vms.json` and `vms/<vm>/aa.csv` give each VM's test.
- **Passes:** 504, and every one exited 0 (`passes.csv`).
- **Parity:** 34 of 34 subject, profile and part cells pass.
- **Invalid:** none (`invalid.csv`).

| VM | Gap | Spread |
|---|---|---|
| `r1` | 0.45 % | 4.33 % |
| `r2` | 0.74 % | 6.09 % |
| `r3` | 0.06 % | 3.82 % |
| `r4` | 0.34 % | 3.25 % |
| `r5` | 0.59 % | 5.21 % |

## Headline: the floor pair

The floor pair ([web/SPEC.md](../../web/SPEC.md#pairs)): putnami-web, next, next-pages, next-cc, react-router and vike `minimal`; the other subjects `default`. The other profiles are in `results.csv` and `summary.md`, and are never compared head to head.

### Part A: a render on each request

KPI `cpu_per_request`, µs, scenario `runtime`, pinned condition. Median (min-max) of 5 rounds.

| Subject | Profile | `/` | `/table/100` | `/table/1000` | `/nested/a/b/c` | `/stream` |
|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 51 (51-53) | 276 (274-279) | 1915 (1905-1962) | 77 (77-81) | 146 (143-157) |
| react-floor | `default` | 28 (28-29) | 224 (222-227) | 1945 (1922-2018) | 46 (46-47) | 88 (87-97) |
| react-floor-node | `default` | 44 (43-45) | 263 (251-282) | 2273 (2238-2421) | 60 (59-61) | 104 (102-105) |
| astro | `default` | 264 (258-315) | 778 (765-823) | 2645 (2577-2729) | 510 (508-643) | 339 (336-398) |
| tanstack-start | `default` | 394 (374-452) | 786 (764-922) | 3596 (3376-4753) | 505 (473-558) | 532 (493-640) |
| waku | `default` | 801 (797-867) | 2622 (2577-2790) | 22017 (21402-23344) | 935 (924-1005) | 1375 (1358-1409) |
| next | `minimal` | 1733 (1694-1874) | 4311 (4257-4407) | 27174 (25353-27372) | 2153 (2109-2239) | 2094 (2076-2170) |
| next-pages | `minimal` | 668 (657-715) | 1175 (1152-1235) | 4410 (4379-4496) | 699 (692-730) | 575 (567-611) |
| react-router | `minimal` | 606 (602-631) | 1318 (1311-1386) | 6110 (6048-6390) | 716 (711-758) | 813 (812-841) |
| vike | `minimal` | 657 (638-777) | 1220 (1202-1930) | 5012 (4996-8320) | 712 (691-863) | 1420 (1399-1499) |

### Part B: the framework's own cache

KPI `cpu_per_request`, µs, scenario `runtime`, pinned condition. Median (min-max) of 5 rounds.

| Subject | Profile | `/` | `/static` | `/isr` | `/tagged` | `/user/cached` | `/user/live` |
|---|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 19 (18-19) | 31 (31-33) | 27 (27-28) | 27 (26-27) | 23 (22-23) | 293 (289-311) |
| react-floor | `default` | 8 (8-9) | 20 (19-21) | 20 (20-20) | 20 (20-21) | 13 (13-14) | 210 (209-215) |
| react-floor-node | `default` | 14 (13-14) | 77 (77-80) | 79 (78-80) | 78 (78-80) | 20 (19-20) | 316 (310-359) |
| astro | `default` | 78 (77-82) | 140 (139-144) | 321 (307-351) | 303 (292-335) | 863 (855-902) | 825 (821-853) |
| tanstack-start | `default` | 396 (391-408) | 3791 (3628-3862) | 3889 (3724-4027) | 3766 (3600-3880) | 798 (784-809) | 781 (768-794) |
| waku | `default` | 149 (146-164) | 559 (553-639) | 27213 (26676-31286) | 25381 (24617-30617) | 3539 (3515-3741) | 3201 (3178-3526) |
| next | `minimal` | 213 (204-219) | 804 (786-841) | 808 (795-837) | 786 (774-819) | 5277 (5098-5583) | 4739 (4594-5094) |
| next-cc | `minimal` | 215 (212-228) | 809 (797-840) | 34052 (32890-37739) | 815 (806-848) | 7112 (7110-7688) | 5595 (5481-5829) |
| next-pages | `minimal` | 128 (125-133) | 397 (389-401) | 396 (390-404) | 384 (381-400) | 1085 (1075-1219) | 1041 (1028-1083) |
| react-router | `minimal` | 81 (81-87) | 5570 (5374-6043) | 6615 (6129-6709) | 6488 (6176-6780) | 1373 (1337-1465) | 1368 (1277-1423) |
| vike | `minimal` | 189 (187-194) | 345 (333-371) | 6938 (6725-7361) | 6868 (6646-7224) | 1597 (1586-1684) | 1505 (1476-1539) |

`next-cc` `/isr` costs 34.1 ms of CPU time per request, because Next.js renders the page from its component cache on each hit. It agrees with `next` `/table/1000` in part A, 27.2 ms.

### The runtime's share

putnami-web and react-floor run on Bun; the other subjects run on Node.js ([web/SPEC.md](../../web/SPEC.md#pairs)). The two floors serve the same pages, so their ratio is the runtime's share.

| Page | react-floor (Bun) | react-floor-node (Node.js) | Node.js / Bun |
|---|---|---|---|
| A `/` | 28 | 44 | 1.54 |
| A `/table/1000` | 1945 | 2273 | 1.17 |
| B `/static` | 20 | 77 | 3.83 |
| B `/user/live` | 210 | 316 | 1.51 |

Each framework's cost over the floor of its own runtime, part A, µs (median of the framework minus median of the floor):

| Subject | Floor | `/` | `/table/100` | `/table/1000` | `/nested/a/b/c` | `/stream` |
|---|---|---|---|---|---|---|
| putnami-web `minimal` | react-floor | 23 | 53 | -30 | 31 | 58 |
| astro | react-floor-node | 220 | 515 | 372 | 450 | 235 |
| tanstack-start | react-floor-node | 351 | 524 | 1323 | 445 | 428 |
| next-pages `minimal` | react-floor-node | 624 | 912 | 2136 | 639 | 471 |
| react-router `minimal` | react-floor-node | 563 | 1055 | 3837 | 656 | 708 |
| vike `minimal` | react-floor-node | 613 | 957 | 2739 | 652 | 1316 |
| waku | react-floor-node | 757 | 2359 | 19744 | 875 | 1271 |
| next `minimal` | react-floor-node | 1689 | 4048 | 24901 | 2093 | 1989 |

On `/table/1000`, putnami-web `minimal` uses 28 % less CPU time than astro (1915 against 2645 µs). On its own runtime, putnami-web costs nothing measurable over its floor there: -30 µs, inside the ranges of the two medians (1905-1962 and 1922-2018 µs). astro costs 372 µs over its floor.

### The price of the defaults

KPI `cpu_per_request`, µs, scenario `runtime`, representative pages: the difference of the medians of two profiles of one subject.

| Subject | Profiles | A `/` | A `/table/1000` | B `/static` | B `/user/live` |
|---|---|---|---|---|---|
| putnami-web | `default` − `minimal` | +21 | +99 | +9 | +62 |
| putnami-web | `minimal` − `bare` | -1 | -29 | +0 | -19 |
| next | `default` − `minimal` | +74 | -20 | +679 | +151 |
| next-cc | `default` − `minimal` | | | +689 | +100 |
| next-pages | `default` − `minimal` | +63 | +495 | +306 | +151 |
| react-router | `default` − `minimal` | +113 | +201 | -18 | +107 |
| vike | `default` − `minimal` | -11 | +656 | +8 | +147 |

A difference smaller than the range of its two medians (`summary.md`) is noise.

### Pinned against quota

Scenario `runtime-quota`: `--cpus=1` over four cores, the anchors only. KPI `cpu_per_request`, µs, median (min-max) of 5 rounds.

| Subject | Profile | A `/` pinned | A `/` quota | A `/table/1000` pinned | A `/table/1000` quota |
|---|---|---|---|---|---|
| putnami-web | `minimal` | 51 (51-53) | 53 (52-53) | 1915 (1905-1962) | 1988 (1964-2052) |
| react-floor | `default` | 28 (28-29) | 29 (29-29) | 1945 (1922-2018) | 1987 (1956-2041) |

### Latency at a fixed rate

KPI `latency_p99`, ms, scenario `fixed-rate`. Each page runs at half the slowest subject's peak rate (`rates.json`). Median (min-max) of 3 rounds.

| Subject | Profile | A `/` | A `/table/1000` | B `/static` |
|---|---|---|---|---|
| putnami-web | `minimal` | 0.28 (0.26-0.33) | 3.62 (3.21-5.01) | 0.55 (0.51-0.58) |
| react-floor | `default` | 0.12 (0.10-0.13) | 3.06 (2.98-3.21) | 0.49 (0.47-0.51) |
| react-floor-node | `default` | 0.11 (0.10-0.12) | 5.50 (5.29-5.92) | 0.60 (0.58-0.60) |
| astro | `default` | 3.23 (2.08-3.30) | 9.10 (6.11-9.55) | 3.40 (1.73-4.39) |
| tanstack-start | `default` | 4.42 (4.09-4.68) | 6.49 (6.40-7.35) | 38.05 (36.15-39.08) |
| waku | `default` | 4.81 (4.52-4.95) | 32.04 (30.92-33.32) | 13.80 (12.49-14.54) |
| next | `minimal` | 52.82 (47.20-54.68) | 47.06 (45.95-50.14) | 3.86 (3.84-4.10) |
| next-cc | `minimal` | - | - | 3.99 (3.84-4.20) |
| next-pages | `minimal` | 11.65 (9.37-12.12) | 8.79 (8.58-9.65) | 3.74 (3.52-3.84) |
| react-router | `minimal` | 9.78 (7.69-13.90) | 12.26 (9.53-12.55) | 52.04 (51.13-56.39) |
| vike | `minimal` | 4.76 (4.67-4.77) | 14.42 (14.39-15.21) | 13.01 (7.97-15.59) |

### Start-up and the browser

Scenarios `startup` (median of the rounds' medians, 5 rounds) and `browser` (part C, 3 rounds). Median (min-max).

| Subject | Profile | `start_to_ready` ms | `memory_idle` MiB | `lcp` ms, A `/` | `lcp` ms, B `/static` | `client_js_bytes` KiB gzip, A `/` |
|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 25.8 (25.2-26.4) | 14.3 (14.1-14.5) | 48 (44-48) | 156 (156-164) | 85.6 |
| react-floor | `default` | 44.7 (43.7-45.4) | 10.2 (10.2-10.4) | 44 (40-48) | 156 (152-156) | 65.2 |
| react-floor-node | `default` | 90.3 (89.9-93.0) | 21.3 (21.1-21.5) | 48 (40-52) | 156 (152-160) | 65.2 |
| astro | `default` | 179.3 (177.9-181.2) | 30.8 (30.7-31.0) | 40 (40-44) | 168 (164-168) | 0.0 |
| tanstack-start | `default` | 121.4 (117.8-122.1) | 25.5 (25.4-25.5) | 52 (48-52) | 204 (196-204) | 107.2 |
| waku | `default` | 109.0 (107.2-110.3) | 26.8 (26.7-27.0) | 48 (48-56) | 180 (172-184) | 85.3 |
| next | `minimal` | 430.2 (429.1-436.8) | 49.1 (49.0-49.2) | 64 (60-68) | 180 (176-180) | 133.5 |
| next-cc | `minimal` | 455.3 (453.1-463.9) | 49.0 (48.7-49.1) | - | 180 (172-180) | - |
| next-pages | `minimal` | 391.8 (390.2-394.9) | 42.4 (42.2-42.5) | 56 (52-56) | 172 (168-176) | 116.0 |
| react-router | `minimal` | 233.8 (232.6-238.2) | 34.5 (34.4-34.8) | 68 (60-68) | 208 (208-216) | 112.7 |
| vike | `minimal` | 260.4 (258.8-262.9) | 48.7 (48.6-48.8) | 56 (52-56) | 168 (168-172) | 92.3 |

Compare the pages of one class at a time ([web/SPEC.md](../../web/SPEC.md#page-classes)). A `/` is a per-request page: astro ships no client script there, every other subject hydrates it. B `/static` is an interactive page, which every subject hydrates.

### The framework's cache

Scenario `cache-behavior`, last round.

| Subject | Profile | `304` on B `/`, `/static`, `/isr`, `/tagged` | Rebuilt by | First `GET` after a publish, ms | Rebuild CPU, µs | 64 readers: rebuild equivalents |
|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 4 of 4 | first `GET` | 23.34 | 3920 | 2.38 |
| astro | `default` | 2 of 4 | first `GET` | 23.62 | 3752 | 45.23 |
| waku | `default` | 0 of 4 | first `GET` | 49.00 | 8277 | 37.03 |
| next | `minimal` | 0 of 4 | first `GET` | 102.62 | 90602 | 0.81 |
| next-cc | `minimal` | 0 of 4 | first `GET` | 173.66 | 153725 | 0.98 |
| next-pages | `minimal` | 0 of 4 | `POST` | 1.14 | 10836 | 1.67 |

The rebuild equivalents are about 1 when the framework rebuilds once for all readers, and up to 64 when it rebuilds once per reader ([web/SPEC.md](../../web/SPEC.md)). react-router, tanstack-start and vike render `/tagged` on each request (`/isr` is 25 to 27 ms old): they have no rebuild to share, so the table leaves them out. `summary.md` has every profile, and `default` sends `304` on the pages of next, next-cc and next-pages.

## Against 2026-12-07

This campaign's definition differs from that of [2026-12-07-web-reference](../2026-12-07-web-reference/) by the harness commit, oha, Node.js and the version of every framework, so no table holds the numbers of both. The floor on Bun is the same in both: react-floor runs React 19.3.1 on Bun 1.4.5, and its medians here are within 1.1 % of those of 2026-12-07 on the pages of part A, and within 3.1 % on those of part B. Each campaign's own ratio, putnami-web `minimal` over react-floor (KPI `cpu_per_request`, scenario `runtime`):

- **Part A:** `/` 1.81, against 2.51 on `@putnami/web` 0.6.2; `/table/100` 1.24 against 1.50; `/table/1000` 0.98 against 1.05; `/nested/a/b/c` 1.68 against 2.41; `/stream` 1.65 against 2.15.
- **Part B:** `/` 2.20 against 2.10; `/static` 1.54 against 1.54; `/isr` 1.35 against 2.30; `/tagged` 1.33 against 1.47; `/user/cached` 1.71 against 1.87; `/user/live` 1.39 against 1.74.

## Where Putnami loses

1. **Client JavaScript.** putnami-web sends 85.6 KiB gzip of JavaScript on A `/`, 20.4 KiB more than react-floor, which hydrates the same page. It is third of the eight framework subjects that serve that page: astro sends 0 and waku 85.3.
2. **The framework's own cost.** On A `/`, putnami-web `minimal` uses 51 µs per request against 28 µs for React alone on Bun: 23 µs of framework, 1.81 times the floor. Its peak rate there is 19,431 requests/s against 35,191. On B `/user/live`, it uses 293 µs against 210 µs.
3. **Memory under load.** putnami-web `minimal` holds 87 MiB on A `/table/1000` against 65 MiB for react-floor, and 106 MiB on B `/user/live` against 53 MiB (KPI `memory_under_load`, scenario `runtime`).
4. **The rebuild after a publish.** When 64 readers ask for `/tagged` at once after a publish, putnami-web uses the CPU time of 2.18 to 2.94 rebuilds over the 3 rounds, where next and next-cc use about one. The rebuild itself costs 3920 µs of CPU time, against 3752 µs for astro and 2355 µs for react-floor.

## Deviations from the method

1. **wrk has no version in the manifest.** wrk prints no version number, so the manifest records its banner. It comes from the Alpine 3.22 package `wrk=4.2.0-r2` of the tools image (`web/harness/tools/Dockerfile`).
2. **The VMs' run logs are not here.** They hold the operator's account paths and no measure. `passes.csv` gives each pass, its duration and its exit status.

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
