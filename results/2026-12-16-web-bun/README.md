# 2026-12-16-web-bun

The campaign of `web` on one shared runtime, Bun ([METHOD.md](../../METHOD.md), section 2; [web/SPEC.md](../../web/SPEC.md), spec version 1): `@putnami/web` 0.7.0 against the Bun variant of eight subjects of six server-rendering frameworks (Next.js has three), and React alone on Bun, on the reference machine ([METHOD.md](../../METHOD.md), section 3). Every subject runs on Bun 1.4.5, so the runtime does not separate them: each result is against React alone on the same runtime.

The campaign on each framework's first runtime is [2026-12-16-web-reference](../2026-12-16-web-reference/). The two campaigns never share a table.

No maintainer has reviewed a subject yet. Every subject is open to correction ([METHOD.md](../../METHOD.md), section 6).

## What ran

| Item | Value |
|---|---|
| Date | 2026-12-16, 10:33 UTC to 12:44 UTC |
| Machine | Google Cloud `c4-highcpu-32`, `us-central1-a`, Intel Xeon Platinum 8581C, one thread per core, all-core turbo |
| System | `ubuntu-2404-noble-amd64-v20261210`: Ubuntu 24.04.5 LTS, kernel 7.0.0-1021-gcp, Docker 29.1.3 |
| Load generators | wrk 4.2.0 from Alpine 3.22, oha 1.17.0 |
| Browser | Chromium 159.0.8154.6 |
| Harness | commit `5d4f791` of this repository |
| Runtimes | One shared runtime, Bun 1.4.5: `web/harness/campaign.sh --runtime bun` (`manifest.json`, `runtimes`) |
| VMs | 5, one per round, as `web/harness/reference.sh` runs them: VM `rK` ran round K. `r1` to `r3` ran every scenario; `r4` and `r5` ran `runtime`, `runtime-quota` and `startup`, the scenarios with 5 rounds |
| Rounds | 5 for `runtime`, `runtime-quota` and `startup`; 3 for `fixed-rate`, `timing`, `browser` and `cache-behavior` ([web/SPEC.md](../../web/SPEC.md#scenarios)). A result is the median of its rounds, with their minimum and maximum |
| Fixed rates | `render:/` 502/s, `render:/table/1000` 24/s, `cache:/static` 25/s (`rates.json`, from `web/harness/rates-bun.json` with `--rates`), set on a reference VM before the rounds, from this campaign's subjects on Bun ([web/harness/README.md](../../web/harness/README.md#fixed-rates)): half the median peak rate of next-bun `default` on `/`, and of react-router-bun `default` on `/table/1000` and B `/static` |

| Subject | Framework | How it runs on Bun | Profiles |
|---|---|---|---|
| `putnami-web` | `@putnami/web` 0.7.0, CLI 0.7.0 | Its first runtime | `default`, `minimal`, `bare` |
| `react-floor` | React 19.3.1, no framework | Its first runtime | `default` |
| `astro-bun` | Astro 7.5.2 | The Node adapter's server, started by Bun | `default` |
| `tanstack-start-bun` | TanStack Start 1.170.1 | Nitro's `bun` preset | `default` |
| `waku-bun` | Waku 1.0.0-rc.6 | Waku's Bun adapter, experimental | `default` |
| `next-bun` | Next.js 16.5.2, App Router | The standalone output, started by Bun | `default`, `minimal` |
| `next-cc-bun` | Next.js 16.5.2, Cache Components, part B only | The standalone output, started by Bun | `default`, `minimal` |
| `next-pages-bun` | Next.js 16.5.2, Pages Router | The standalone output, started by Bun | `default`, `minimal` |
| `react-router-bun` | React Router 8.5.4 | The Node.js servers, started by Bun | `default`, `minimal` |
| `vike-bun` | Vike 0.5.1 | The production server, started by Bun | `default`, `minimal` |

Each subject's README, "On Bun", names the documentation its variant follows. React Router and Astro document no production server on Bun, and Bun has no guide for one: Bun starts their Node.js servers ([METHOD.md](../../METHOD.md), section 2). `manifest.json` records every image by digest.

## Validity

- **A/A test:** every VM passed. The gap between the medians of A and B is 0.05 % to 0.57 % (limit 3 %). `vms.json` and `vms/<vm>/aa.csv` give each VM's test.
- **Passes:** 466, and every one exited 0 (`passes.csv`).
- **Parity:** 32 of 32 subject, profile and part cells pass.
- **Invalid:** none (`invalid.csv`).

| VM | Gap | Spread |
|---|---|---|
| `r1` | 0.10 % | 1.85 % |
| `r2` | 0.05 % | 1.28 % |
| `r3` | 0.05 % | 3.48 % |
| `r4` | 0.57 % | 3.80 % |
| `r5` | 0.18 % | 3.29 % |

## Headline: the floor pair

The floor pair ([web/SPEC.md](../../web/SPEC.md#pairs)): putnami-web, next-bun, next-pages-bun, next-cc-bun, react-router-bun and vike-bun `minimal`; the other subjects `default`. The other profiles are in `results.csv` and `summary.md`, and are never compared head to head.

### × React alone on Bun

KPI `cpu_per_request`, scenario `runtime`, pinned condition: the median of the subject over the median of react-floor, 5 rounds. 1.00 is React alone.

| Subject | Profile | A `/` | A `/table/100` | A `/table/1000` | A `/nested/a/b/c` | A `/stream` |
|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 1.81 | 1.24 | 0.99 | 1.70 | 1.64 |
| astro-bun | `default` | 4.06 | 1.85 | 1.15 | 5.41 | 2.86 |
| tanstack-start-bun | `default` | 6.38 | 2.53 | 1.47 | 6.28 | 4.35 |
| waku-bun | `default` | 15.77 | 7.06 | 6.32 | 12.82 | 8.83 |
| next-bun | `minimal` | 35.30 | 10.88 | 7.98 | 28.05 | 14.80 |
| next-pages-bun | `minimal` | 16.85 | 3.51 | 1.30 | 10.88 | 4.45 |
| react-router-bun | `minimal` | 28.95 | 13.17 | 11.00 | 26.63 | 16.82 |
| vike-bun | `minimal` | 13.21 | 4.06 | 2.32 | 9.91 | 9.62 |

| Subject | Profile | B `/` | B `/static` | B `/isr` | B `/tagged` | B `/user/cached` | B `/user/live` |
|---|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 2.16 | 1.59 | 1.37 | 1.31 | 1.80 | 1.39 |
| astro-bun | `default` | 6.36 | 4.18 | 6.51 | 6.55 | 38.88 | 2.36 |
| tanstack-start-bun | `default` | 20.68 | 142.05 | 141.50 | 140.24 | 44.31 | 2.70 |
| waku-bun | `default` | 6.68 | 4.95 | 771.22 | 748.27 | 137.82 | 6.92 |
| next-bun | `minimal` | 18.20 | 19.41 | 11.90 | 13.85 | 234.48 | 12.74 |
| next-cc-bun | `minimal` | 18.66 | 19.44 | 914.90 | 13.15 | 318.40 | 15.37 |
| next-pages-bun | `minimal` | 8.86 | 24.79 | 8.69 | 33.82 | 56.37 | 3.49 |
| react-router-bun | `minimal` | 6.53 | 1035.20 | 1046.10 | 1053.87 | 254.08 | 15.24 |
| vike-bun | `minimal` | 7.96 | 8.24 | 263.03 | 251.33 | 73.12 | 4.36 |

On every page of both parts, putnami-web `minimal` uses less CPU time per request than each framework subject, in every round: the slowest round of putnami-web is below the fastest round of each framework. The closest is astro-bun on A `/table/1000`: 1944 µs against 2248 µs, 13.5 % less.

### Part A: a render on each request

KPI `cpu_per_request`, µs, scenario `runtime`, pinned condition. Median (min-max) of 5 rounds.

| Subject | Profile | `/` | `/table/100` | `/table/1000` | `/nested/a/b/c` | `/stream` |
|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 51 (50-53) | 279 (274-290) | 1944 (1910-2045) | 78 (76-81) | 144 (144-167) |
| react-floor | `default` | 28 (26-29) | 224 (219-229) | 1959 (1887-2042) | 46 (44-48) | 88 (88-98) |
| astro-bun | `default` | 114 (113-120) | 415 (409-450) | 2248 (2184-2418) | 247 (243-272) | 253 (250-268) |
| tanstack-start-bun | `default` | 180 (174-191) | 568 (560-591) | 2881 (2808-3046) | 286 (275-303) | 385 (375-419) |
| waku-bun | `default` | 444 (434-476) | 1583 (1570-1749) | 12381 (12117-14104) | 585 (571-647) | 780 (774-841) |
| next-bun | `minimal` | 993 (988-1158) | 2441 (2388-2743) | 15632 (15602-17371) | 1280 (1257-1447) | 1308 (1293-1460) |
| next-pages-bun | `minimal` | 474 (462-509) | 788 (765-847) | 2544 (2494-2754) | 497 (489-545) | 393 (378-437) |
| react-router-bun | `minimal` | 814 (808-838) | 2955 (2878-3059) | 21544 (20364-23474) | 1216 (1173-1267) | 1486 (1450-1602) |
| vike-bun | `minimal` | 372 (361-392) | 911 (895-951) | 4551 (4468-4844) | 452 (450-490) | 850 (840-956) |

### Part B: the framework's own cache

KPI `cpu_per_request`, µs, scenario `runtime`, pinned condition. Median (min-max) of 5 rounds.

| Subject | Profile | `/` | `/static` | `/isr` | `/tagged` | `/user/cached` | `/user/live` |
|---|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 18 (18-20) | 32 (31-32) | 28 (27-28) | 27 (26-28) | 23 (22-24) | 292 (288-338) |
| react-floor | `default` | 9 (8-10) | 20 (19-20) | 20 (20-21) | 20 (20-20) | 13 (12-14) | 210 (203-225) |
| astro-bun | `default` | 54 (54-55) | 83 (83-86) | 130 (128-139) | 133 (132-135) | 505 (498-571) | 496 (483-553) |
| tanstack-start-bun | `default` | 177 (173-187) | 2824 (2788-3032) | 2836 (2736-3039) | 2844 (2807-3046) | 576 (567-631) | 567 (556-614) |
| waku-bun | `default` | 57 (56-65) | 98 (97-101) | 15455 (14824-17404) | 15175 (14982-17396) | 1790 (1757-2087) | 1453 (1414-1747) |
| next-bun | `minimal` | 155 (153-159) | 386 (315-398) | 238 (231-251) | 281 (265-296) | 3046 (3007-3401) | 2675 (2646-3007) |
| next-cc-bun | `minimal` | 159 (153-161) | 386 (321-400) | 18335 (17891-19915) | 267 (258-272) | 4136 (4037-4734) | 3227 (3165-3601) |
| next-pages-bun | `minimal` | 76 (74-80) | 493 (271-507) | 174 (161-201) | 686 (183-722) | 732 (732-915) | 733 (705-878) |
| react-router-bun | `minimal` | 56 (55-59) | 20580 (19840-22689) | 20964 (19445-23247) | 21373 (20709-24026) | 3300 (3131-3579) | 3202 (3055-3435) |
| vike-bun | `minimal` | 68 (67-74) | 164 (163-173) | 5271 (5089-5644) | 5097 (4975-5543) | 950 (929-1044) | 915 (900-1013) |

react-router-bun renders B `/static`, `/isr` and `/tagged` on each request, at 20.6 to 21.4 ms of CPU time per request: the cost of A `/table/1000`, 21.5 ms.

### Each framework's cost over React alone

KPI `cpu_per_request`, µs, scenario `runtime`, part A: the median of the subject minus the median of react-floor. Every subject's floor is react-floor, on the same runtime.

| Subject | `/` | `/table/100` | `/table/1000` | `/nested/a/b/c` | `/stream` |
|---|---|---|---|---|---|
| putnami-web `minimal` | 23 | 55 | -15 | 32 | 56 |
| astro-bun `default` | 86 | 191 | 288 | 201 | 164 |
| tanstack-start-bun `default` | 151 | 343 | 922 | 241 | 296 |
| next-pages-bun `minimal` | 446 | 563 | 585 | 451 | 304 |
| vike-bun `minimal` | 343 | 687 | 2592 | 407 | 761 |
| waku-bun `default` | 415 | 1359 | 10422 | 540 | 692 |
| next-bun `minimal` | 965 | 2216 | 13673 | 1235 | 1219 |
| react-router-bun `minimal` | 786 | 2731 | 19585 | 1170 | 1398 |

On A `/table/1000`, putnami-web costs nothing measurable over React alone: -15 µs, inside the ranges of the two medians (1910-2045 and 1887-2042 µs).

### The price of the defaults

KPI `cpu_per_request`, µs, scenario `runtime`, representative pages: the difference of the medians of two profiles of one subject.

| Subject | Profiles | A `/` | A `/table/1000` | B `/static` | B `/user/live` |
|---|---|---|---|---|---|
| putnami-web | `default` − `minimal` | +21 | +95 | +8 | +60 |
| putnami-web | `minimal` − `bare` | -0 | -4 | +1 | -21 |
| next-bun | `default` − `minimal` | +17 | +164 | +618 | +162 |
| next-cc-bun | `default` − `minimal` | | | +620 | +212 |
| next-pages-bun | `default` − `minimal` | -4 | +149 | -39 | -53 |
| react-router-bun | `default` − `minimal` | +77 | -664 | +908 | +150 |
| vike-bun | `default` − `minimal` | -8 | +20 | +1 | +35 |

A difference smaller than the range of its two medians (`summary.md`) is noise.

### Pinned against quota

Scenario `runtime-quota`: `--cpus=1` over four cores, the anchors only. KPI `cpu_per_request`, µs, median (min-max) of 5 rounds.

| Subject | Profile | A `/` pinned | A `/` quota | A `/table/1000` pinned | A `/table/1000` quota |
|---|---|---|---|---|---|
| putnami-web | `minimal` | 51 (50-53) | 52 (52-54) | 1944 (1910-2045) | 1995 (1966-2089) |
| react-floor | `default` | 28 (26-29) | 29 (27-29) | 1959 (1887-2042) | 1975 (1954-2075) |

### Latency at a fixed rate

KPI `latency_p99`, ms, scenario `fixed-rate`. Each page runs at the rate of `rates.json`: half the slowest subject's peak rate on this campaign's runtime. Median (min-max) of 3 rounds.

| Subject | Profile | A `/` | A `/table/1000` | B `/static` |
|---|---|---|---|---|
| putnami-web | `minimal` | 0.27 (0.26-0.28) | 3.61 (3.54-3.76) | 0.84 (0.61-0.92) |
| react-floor | `default` | 0.11 (0.11-0.11) | 2.79 (2.58-2.94) | 0.56 (0.51-0.58) |
| astro-bun | `default` | 0.47 (0.46-0.49) | 3.63 (3.51-3.72) | 1.46 (1.04-1.53) |
| tanstack-start-bun | `default` | 0.49 (0.48-0.49) | 8.39 (7.45-8.67) | 29.98 (29.61-30.06) |
| waku-bun | `default` | 3.18 (2.65-3.48) | 16.64 (16.64-17.32) | 0.93 (0.78-1.05) |
| next-bun | `minimal` | 52.39 (49.97-58.47) | 23.44 (19.82-27.52) | 1.62 (1.18-1.94) |
| next-cc-bun | `minimal` | - | - | 1.36 (1.23-1.60) |
| next-pages-bun | `minimal` | 1.70 (1.36-1.88) | 5.00 (4.36-5.75) | 1.05 (0.98-1.06) |
| react-router-bun | `minimal` | 3.92 (3.88-4.12) | 38.28 (37.21-40.13) | 78.33 (73.34-80.13) |
| vike-bun | `minimal` | 1.47 (1.42-1.51) | 12.70 (12.26-14.40) | 0.93 (0.92-1.14) |

### Start-up and the browser

Scenarios `startup` (median of the rounds' medians, 5 rounds) and `browser` (part C, 3 rounds). Median (min-max).

| Subject | Profile | `start_to_ready` ms | `memory_idle` MiB | `lcp` ms, A `/` | `lcp` ms, B `/static` | `client_js_bytes` KiB gzip, A `/` |
|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 27.0 (24.8-28.1) | 14.4 (13.9-14.5) | 48 (44-52) | 156 (148-156) | 85.6 |
| react-floor | `default` | 44.5 (41.8-45.3) | 10.3 (10.2-10.5) | 44 (44-44) | 156 (152-156) | 65.2 |
| astro-bun | `default` | 147.8 (143.4-151.7) | 21.3 (21.1-22.0) | 40 (40-44) | 160 (156-164) | 0.0 |
| tanstack-start-bun | `default` | 95.5 (91.7-99.4) | 16.2 (15.8-16.6) | 48 (48-48) | 200 (196-200) | 107.2 |
| waku-bun | `default` | 42.0 (40.7-44.4) | 15.3 (15.2-15.8) | 56 (56-64) | 172 (164-180) | 85.3 |
| next-bun | `minimal` | 483.2 (470.9-495.6) | 54.1 (53.8-55.4) | 72 (64-76) | 172 (172-176) | 133.5 |
| next-cc-bun | `minimal` | 526.8 (511.6-539.2) | 51.9 (51.5-52.0) | - | 176 (168-180) | - |
| next-pages-bun | `minimal` | 418.0 (407.7-428.6) | 43.5 (43.1-45.4) | 56 (52-56) | 164 (160-172) | 116.0 |
| react-router-bun | `minimal` | 186.9 (181.1-188.6) | 24.2 (24.0-24.6) | 64 (56-64) | 160 (152-172) | 112.7 |
| vike-bun | `minimal` | 92.8 (89.9-93.8) | 20.4 (20.2-20.5) | 52 (52-52) | 156 (156-172) | 92.3 |

Compare the pages of one class at a time ([web/SPEC.md](../../web/SPEC.md#page-classes)). A `/` is a per-request page: astro-bun ships no client script there, every other subject hydrates it. B `/static` is an interactive page, which every subject hydrates.

### The framework's cache

Scenario `cache-behavior`, last round.

| Subject | Profile | `304` on B `/`, `/static`, `/isr`, `/tagged` | Rebuilt by | First `GET` after a publish, ms | Rebuild CPU, µs | 64 readers: rebuild equivalents |
|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 4 of 4 | first `GET` | 23.64 | 3589 | 2.7 |
| astro-bun | `default` | 2 of 4 | first `GET` | 23.37 | 4158 | 40.57 |
| waku-bun | `default` | 0 of 4 | first `GET` | 44.55 | 4722 | 8.83 |
| next-bun | `minimal` | 0 of 4 | first `GET` | 74.05 | 57524 | 0.99 |
| next-cc-bun | `minimal` | 0 of 4 | first `GET` | 110.14 | 98388 | 0.93 |
| next-pages-bun | `minimal` | 0 of 4 | `POST` | 0.86 | 8158 | 2.83 |

The rebuild equivalents are about 1 when the framework rebuilds once for all readers, and up to 64 when it rebuilds once per reader ([web/SPEC.md](../../web/SPEC.md)). react-router-bun, tanstack-start-bun and vike-bun render `/tagged` on each request (`/isr` is 24 to 76 ms old): they have no rebuild to share, so the table leaves them out. `summary.md` has every profile, and `default` sends `304` on the pages of next-bun, next-cc-bun and next-pages-bun.

## Against 2026-12-07

This campaign's definition differs from that of [2026-12-07-web-bun](../2026-12-07-web-bun/) by the harness commit, oha, the fixed rates and the version of every framework, so no table holds the numbers of both. The floor is the same in both: react-floor runs React 19.3.1 on Bun 1.4.5, and its medians here are within 0.7 % of those of 2026-12-07 on the pages of part A, and within 3.8 % on those of part B. Each campaign's own ratio, putnami-web `minimal` over react-floor (KPI `cpu_per_request`, scenario `runtime`):

- **Part A:** `/` 1.81, against 2.48 on `@putnami/web` 0.6.2; `/table/100` 1.24 against 1.47; `/table/1000` 0.99 against 1.03; `/nested/a/b/c` 1.70 against 2.42; `/stream` 1.64 against 2.06.
- **Part B:** `/` 2.16 against 2.05; `/static` 1.59 against 1.56; `/isr` 1.37 against 2.28; `/tagged` 1.31 against 1.40; `/user/cached` 1.80 against 1.87; `/user/live` 1.39 against 1.60.

## Where Putnami loses

1. **Client JavaScript.** putnami-web sends 85.6 KiB gzip of JavaScript on A `/`, 20.4 KiB more than react-floor, which hydrates the same page. It is third of the eight framework subjects that serve that page: astro-bun sends 0 and waku-bun 85.3.
2. **The framework's own cost.** On A `/`, putnami-web `minimal` uses 51 µs per request against 28 µs for React alone: 23 µs of framework, 1.81 times the floor. Its peak rate there is 19,680 requests/s against 35,556. On B `/user/live`, it uses 292 µs against 210 µs.
3. **Memory under load.** On B `/user/live`, putnami-web `minimal` holds 105 MiB, against 66 MiB for tanstack-start-bun, 79 MiB for astro-bun, 85 MiB for vike-bun and 100 MiB for react-router-bun. On A `/table/1000`, it holds 88 MiB, against 80 MiB for vike-bun and 65 MiB for react-floor (KPI `memory_under_load`, scenario `runtime`).
4. **Latency on B `/static` at a fixed rate.** At 25 requests/s, putnami-web `minimal` answers in 0.84 ms at the 99th percentile, against 0.56 ms for react-floor (KPI `latency_p99`, scenario `fixed-rate`). Every framework subject is slower there.
5. **The rebuild after a publish.** When 64 readers ask for `/tagged` at once after a publish, putnami-web uses the CPU time of 1.65 to 2.70 rebuilds over the 3 rounds, where next-bun and next-cc-bun use about one. The rebuild itself costs 3589 µs of CPU time, against 2355 µs for react-floor.

## Deviations from the method

1. **wrk has no version in the manifest.** wrk prints no version number, so the manifest records its banner. It comes from the Alpine 3.22 package `wrk=4.2.0-r2` of the tools image (`web/harness/tools/Dockerfile`).
2. **The VMs' run logs are not here.** They hold the operator's account paths and no measure. `passes.csv` gives each pass, its duration and its exit status.

## Files

| File | Content |
|---|---|
| `manifest.json` | The campaign's definition and runtimes, every image's versions and digest, each VM and its A/A test, the fixed rates |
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
