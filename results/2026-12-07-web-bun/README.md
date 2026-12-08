# 2026-12-07-web-bun

The campaign of `web` on one shared runtime, Bun ([METHOD.md](../../METHOD.md), section 2; [web/SPEC.md](../../web/SPEC.md), spec version 1): `@putnami/web` 0.6.2 against the Bun variant of eight subjects of six server-rendering frameworks (Next.js has three), and React alone on Bun, on the reference machine ([METHOD.md](../../METHOD.md), section 3). Every subject runs on Bun 1.4.5, so the runtime does not separate them: each result is against React alone on the same runtime.

The campaign on each framework's first runtime is [2026-12-07-web-reference](../2026-12-07-web-reference/). The two campaigns never share a table.

No maintainer has reviewed a subject yet. Every subject is open to correction ([METHOD.md](../../METHOD.md), section 6).

## What ran

| Item | Value |
|---|---|
| Date | 2026-12-07, 21:38 UTC to 23:56 UTC |
| Machine | Google Cloud `c4-highcpu-32`, `us-central1-a`, Intel Xeon Platinum 8581C, one thread per core, all-core turbo |
| System | Ubuntu 24.04.5 LTS, kernel 7.0.0-1021-gcp, Docker 29.1.3 |
| Load generators | wrk from Alpine 3.22, oha 1.16.0 |
| Browser | Chromium 159.0.8154.6 |
| Harness | tag `2026-12-07-web` of this repository |
| Runtimes | One shared runtime, Bun 1.4.5: `web/harness/campaign.sh --runtime bun` (`manifest.json`, `runtimes`) |
| VMs | 5, by `web/harness/reference.sh`: VM `rK` ran round K. `r1` to `r3` ran every scenario; `r4` and `r5` ran `runtime`, `runtime-quota` and `startup`, the scenarios with 5 rounds |
| Rounds | 5 for `runtime`, `runtime-quota` and `startup`; 3 for `fixed-rate`, `timing`, `browser` and `cache-behavior` ([web/SPEC.md](../../web/SPEC.md#scenarios)). A result is the median of its rounds, with their minimum and maximum |
| Fixed rates | `render:/` 284/s, `render:/table/1000` 18/s, `cache:/static` 89/s (`rates.json`) |

| Subject | Framework | How it runs on Bun | Profiles |
|---|---|---|---|
| `putnami-web` | `@putnami/web` 0.6.2, CLI 0.6.2 | Its first runtime | `default`, `minimal`, `bare` |
| `react-floor` | React 19.3.1, no framework | Its first runtime | `default` |
| `astro-bun` | Astro 7.4.14 | The Node adapter's server, started by Bun | `default` |
| `tanstack-start-bun` | TanStack Start 1.170.1 | Nitro's `bun` preset | `default` |
| `waku-bun` | Waku 1.0.0-rc.5 | Waku's Bun adapter, experimental | `default` |
| `next-bun` | Next.js 16.5.0, App Router | The standalone output, started by Bun | `default`, `minimal` |
| `next-cc-bun` | Next.js 16.5.0, Cache Components, part B only | The standalone output, started by Bun | `default`, `minimal` |
| `next-pages-bun` | Next.js 16.5.0, Pages Router | The standalone output, started by Bun | `default`, `minimal` |
| `react-router-bun` | React Router 8.5.3 | The Node.js servers, started by Bun | `default`, `minimal` |
| `vike-bun` | Vike 0.4.271 | The production server, started by Bun | `default`, `minimal` |

Each subject's README, "On Bun", names the documentation its variant follows. React Router and Astro document no production server on Bun, and Bun has no guide for one: Bun starts their Node.js servers ([METHOD.md](../../METHOD.md), section 2). `manifest.json` records every image by digest.

## Validity

- **A/A test:** every VM passed. The gap between the medians of A and B is 0.03 % to 0.88 % (limit 3 %). `vms.json` and `vms/<vm>/aa.csv` give each VM's test.
- **Passes:** 466, and every one exited 0 (`passes.csv`).
- **Parity:** 32 of 32 subject, profile and part cells pass.
- **Invalid:** 8 passes (`invalid.csv`): Vike `/stream` in `runtime`, 5 passes (deviation 1), and React Router B `/static` in `fixed-rate`, 3 passes (deviation 2).

| VM | Gap | Spread |
|---|---|---|
| `r1` | 0.13 % | 5.64 % |
| `r2` | 0.08 % | 5.11 % |
| `r3` | 0.88 % | 6.07 % |
| `r4` | 0.03 % | 6.16 % |
| `r5` | 0.49 % | 6.03 % |

## Headline: the floor pair

The floor pair ([web/SPEC.md](../../web/SPEC.md#pairs)): putnami-web, next-bun, next-pages-bun, next-cc-bun, react-router-bun and vike-bun `minimal`; the other subjects `default`. The other profiles are in `results.csv` and `summary.md`, and are never compared head to head.

### × React alone on Bun

KPI `cpu_per_request`, scenario `runtime`, pinned condition: the median of the subject over the median of react-floor, 5 rounds. 1.00 is React alone.

| Subject | Profile | A `/` | A `/table/100` | A `/table/1000` | A `/nested/a/b/c` | A `/stream` |
|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 2.48 | 1.47 | 1.03 | 2.42 | 2.06 |
| astro-bun | `default` | 3.92 | 1.82 | 1.14 | 5.28 | 2.83 |
| tanstack-start-bun | `default` | 6.76 | 2.57 | 1.50 | 6.43 | 4.59 |
| waku-bun | `default` | 15.77 | 7.17 | 6.40 | 12.45 | 8.69 |
| next-bun | `minimal` | 37.17 | 11.36 | 7.95 | 28.13 | 15.03 |
| next-pages-bun | `minimal` | 17.35 | 3.47 | 1.29 | 10.67 | 4.42 |
| react-router-bun | `minimal` | 28.87 | 13.31 | 11.36 | 26.28 | 16.72 |
| vike-bun | `minimal` | 14.81 | 4.28 | 2.44 | 10.76 | invalid |

| Subject | Profile | B `/` | B `/static` | B `/isr` | B `/tagged` | B `/user/cached` | B `/user/live` |
|---|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 2.05 | 1.56 | 2.28 | 1.40 | 1.87 | 1.60 |
| astro-bun | `default` | 6.02 | 4.08 | 6.58 | 6.35 | 39.41 | 2.22 |
| tanstack-start-bun | `default` | 20.56 | 144.68 | 141.10 | 140.51 | 46.03 | 2.64 |
| waku-bun | `default` | 6.44 | 4.94 | 788.52 | 770.64 | 144.25 | 6.89 |
| next-bun | `minimal` | 17.67 | 19.65 | 11.71 | 13.45 | 237.86 | 12.41 |
| next-cc-bun | `minimal` | 17.83 | 18.17 | 928.26 | 12.83 | 327.93 | 15.12 |
| next-pages-bun | `minimal` | 8.48 | 22.22 | 8.12 | 33.21 | 60.03 | 3.34 |
| react-router-bun | `minimal` | 6.22 | 1059.24 | 1056.54 | 1065.28 | 263.20 | 14.97 |
| vike-bun | `minimal` | 12.31 | 11.55 | 263.40 | 253.99 | 79.21 | 4.56 |

On every page of both parts, putnami-web `minimal` uses less CPU time per request than each framework subject, in every round: the slowest round of putnami-web is below the fastest round of each framework. The closest is astro-bun on A `/table/1000`: 2030 µs against 2241 µs, 10 % less.

### Part A: a render on each request

KPI `cpu_per_request`, µs, scenario `runtime`, pinned condition. Median (min-max) of 5 rounds.

| Subject | Profile | `/` | `/table/100` | `/table/1000` | `/nested/a/b/c` | `/stream` |
|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 70 (68-72) | 330 (327-352) | 2030 (1993-2128) | 111 (109-115) | 182 (177-208) |
| react-floor | `default` | 28 (28-29) | 224 (223-230) | 1966 (1930-2052) | 46 (46-48) | 88 (88-103) |
| astro-bun | `default` | 110 (109-117) | 406 (403-451) | 2241 (2220-2417) | 243 (242-285) | 250 (247-275) |
| tanstack-start-bun | `default` | 190 (187-201) | 574 (567-611) | 2955 (2843-3119) | 296 (292-316) | 405 (384-443) |
| waku-bun | `default` | 443 (434-491) | 1604 (1569-1804) | 12570 (12270-14318) | 572 (568-637) | 766 (757-854) |
| next-bun | `minimal` | 1043 (967-1183) | 2538 (2402-2788) | 15632 (15608-17356) | 1293 (1258-1462) | 1325 (1278-1447) |
| next-pages-bun | `minimal` | 487 (457-515) | 775 (766-884) | 2541 (2531-2871) | 490 (482-559) | 390 (385-454) |
| react-router-bun | `minimal` | 810 (797-854) | 2976 (2931-3064) | 22321 (21229-24805) | 1208 (1178-1295) | 1474 (1443-1682) |
| vike-bun | `minimal` | 416 (404-455) | 958 (947-999) | 4788 (4697-4990) | 495 (488-545) | invalid |

### Part B: the framework's own cache

KPI `cpu_per_request`, µs, scenario `runtime`, pinned condition. Median (min-max) of 5 rounds.

| Subject | Profile | `/` | `/static` | `/isr` | `/tagged` | `/user/cached` | `/user/live` |
|---|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 18 (18-19) | 31 (30-31) | 46 (46-47) | 28 (28-29) | 23 (23-25) | 342 (339-402) |
| react-floor | `default` | 9 (9-9) | 20 (20-20) | 20 (20-21) | 20 (20-21) | 13 (12-13) | 213 (208-236) |
| astro-bun | `default` | 53 (53-56) | 80 (80-88) | 133 (131-157) | 129 (126-147) | 493 (485-606) | 474 (469-587) |
| tanstack-start-bun | `default` | 182 (180-198) | 2852 (2818-3121) | 2860 (2807-3181) | 2865 (2807-3133) | 576 (571-656) | 563 (555-638) |
| waku-bun | `default` | 57 (57-60) | 97 (97-108) | 15983 (15641-17655) | 15713 (15162-17386) | 1805 (1799-2142) | 1469 (1437-1778) |
| next-bun | `minimal` | 157 (154-162) | 387 (314-413) | 237 (229-257) | 274 (260-281) | 2976 (2973-3437) | 2646 (2624-3046) |
| next-cc-bun | `minimal` | 158 (153-165) | 358 (348-408) | 18816 (17761-21138) | 262 (252-275) | 4102 (3899-4806) | 3223 (3172-3681) |
| next-pages-bun | `minimal` | 75 (74-86) | 438 (287-472) | 165 (162-178) | 677 (182-872) | 751 (730-913) | 713 (699-876) |
| react-router-bun | `minimal` | 55 (54-58) | 20878 (20388-23714) | 21416 (20583-23458) | 21721 (21152-24152) | 3293 (3247-3557) | 3192 (3156-3411) |
| vike-bun | `minimal` | 109 (109-111) | 228 (225-249) | 5339 (5295-5932) | 5179 (5153-5802) | 991 (976-1118) | 972 (949-1103) |

react-router-bun renders B `/static`, `/isr` and `/tagged` on each request, at 20.9 to 21.7 ms of CPU time per request: the cost of A `/table/1000`, 22.3 ms.

### Each framework's cost over React alone

KPI `cpu_per_request`, µs, scenario `runtime`, part A: the median of the subject minus the median of react-floor. Every subject's floor is react-floor, on the same runtime.

| Subject | `/` | `/table/100` | `/table/1000` | `/nested/a/b/c` | `/stream` |
|---|---|---|---|---|---|
| putnami-web `minimal` | 42 | 106 | 64 | 65 | 94 |
| astro-bun `default` | 82 | 183 | 275 | 197 | 161 |
| tanstack-start-bun `default` | 162 | 351 | 990 | 250 | 316 |
| next-pages-bun `minimal` | 459 | 551 | 575 | 444 | 302 |
| vike-bun `minimal` | 388 | 734 | 2823 | 449 | invalid |
| waku-bun `default` | 415 | 1380 | 10604 | 526 | 678 |
| next-bun `minimal` | 1015 | 2315 | 13667 | 1247 | 1237 |
| react-router-bun `minimal` | 782 | 2752 | 20356 | 1162 | 1386 |

### The price of the defaults

KPI `cpu_per_request`, µs, scenario `runtime`, representative pages: the difference of the medians of two profiles of one subject.

| Subject | Profiles | A `/` | A `/table/1000` | B `/static` | B `/user/live` |
|---|---|---|---|---|---|
| putnami-web | `default` − `minimal` | +18 | +100 | +7 | +59 |
| putnami-web | `minimal` − `bare` | +1 | -26 | +1 | -25 |
| next-bun | `default` − `minimal` | -48 | -26 | +583 | +137 |
| next-cc-bun | `default` − `minimal` | | | +640 | +555 |
| next-pages-bun | `default` − `minimal` | -23 | +236 | +7 | +20 |
| react-router-bun | `default` − `minimal` | +69 | -1259 | +490 | +230 |
| vike-bun | `default` − `minimal` | -1 | +51 | +8 | +60 |

A difference smaller than the range of its two medians (`summary.md`) is noise.

### Pinned against quota

Scenario `runtime-quota`: `--cpus=1` over four cores, the anchors only. KPI `cpu_per_request`, µs, median (min-max) of 5 rounds.

| Subject | Profile | A `/` pinned | A `/` quota | A `/table/1000` pinned | A `/table/1000` quota |
|---|---|---|---|---|---|
| putnami-web | `minimal` | 70 (68-72) | 70 (69-73) | 2030 (1993-2128) | 2088 (2066-2221) |
| react-floor | `default` | 28 (28-29) | 29 (28-30) | 1966 (1930-2052) | 1982 (1964-2090) |

### Latency at a fixed rate

KPI `latency_p99`, ms, scenario `fixed-rate`. Each page runs at the rate of `rates.json` ([web/SPEC.md](../../web/SPEC.md#scenarios)). Median (min-max) of 3 rounds.

| Subject | Profile | A `/` | A `/table/1000` | B `/static` |
|---|---|---|---|---|
| putnami-web | `minimal` | 0.30 (0.29-0.42) | 5.14 (4.46-5.98) | 0.54 (0.50-0.54) |
| react-floor | `default` | 0.11 (0.11-0.17) | 3.49 (2.73-3.77) | 0.47 (0.45-0.49) |
| astro-bun | `default` | 0.45 (0.44-0.59) | 3.76 (3.74-4.83) | 0.72 (0.71-0.89) |
| tanstack-start-bun | `default` | 0.46 (0.46-0.60) | 8.92 (8.55-10.09) | 30.98 (30.25-33.28) |
| waku-bun | `default` | 2.37 (2.27-2.96) | 18.31 (17.83-22.08) | 0.73 (0.68-0.76) |
| next-bun | `minimal` | 6.98 (5.13-9.98) | 37.89 (24.39-40.27) | 1.22 (1.11-1.24) |
| next-cc-bun | `minimal` | - | - | 1.19 (1.09-1.31) |
| next-pages-bun | `minimal` | 1.13 (0.79-1.67) | 6.41 (5.71-10.41) | 0.90 (0.88-0.93) |
| react-router-bun | `minimal` | 2.16 (2.08-3.17) | 41.21 (39.28-48.47) | invalid |
| vike-bun | `minimal` | 1.41 (1.39-1.83) | 15.35 (14.40-17.31) | 1.33 (1.27-1.51) |

### Start-up and the browser

Scenarios `startup` (median of the rounds' medians, 5 rounds) and `browser` (part C, 3 rounds). Median (min-max).

| Subject | Profile | `start_to_ready` ms | `memory_idle` MiB | `lcp` ms, A `/` | `lcp` ms, B `/static` | `client_js_bytes` KiB gzip, A `/` |
|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 25.6 (24.7-25.8) | 14.2 (14.1-14.4) | 44 (44-48) | 156 (156-164) | 108.3 |
| react-floor | `default` | 45.3 (45.1-45.9) | 10.2 (10.1-10.2) | 44 (40-48) | 160 (152-164) | 65.2 |
| astro-bun | `default` | 147.7 (145.7-151.2) | 21.4 (21.1-21.8) | 44 (40-44) | 168 (160-180) | 0.0 |
| tanstack-start-bun | `default` | 95.0 (94.1-95.8) | 15.7 (15.6-16.3) | 52 (44-56) | 204 (200-216) | 107.3 |
| waku-bun | `default` | 43.2 (43.0-46.2) | 15.2 (14.4-15.5) | 56 (52-56) | 180 (172-188) | 85.2 |
| next-bun | `minimal` | 484.5 (481.7-496.4) | 54.0 (53.9-54.2) | 64 (64-80) | 184 (180-184) | 133.5 |
| next-cc-bun | `minimal` | 525.5 (523.1-541.3) | 51.6 (51.5-51.7) | - | 184 (172-192) | - |
| next-pages-bun | `minimal` | 419.9 (418.2-431.3) | 43.4 (43.3-44.0) | 60 (56-64) | 172 (168-180) | 116.0 |
| react-router-bun | `minimal` | 186.2 (183.4-189.7) | 24.1 (24.1-24.4) | 64 (60-76) | 152 (136-156) | 112.5 |
| vike-bun | `minimal` | 97.3 (96.2-97.8) | 20.6 (20.3-20.6) | 56 (52-56) | 176 (168-180) | 95.5 |

Compare the pages of one class at a time ([web/SPEC.md](../../web/SPEC.md#page-classes)). A `/` is a per-request page: astro-bun ships no client script there, every other subject hydrates it. B `/static` is an interactive page, which every subject hydrates.

### The framework's cache

Scenario `cache-behavior`, last round.

| Subject | Profile | `304` on B `/`, `/static`, `/isr`, `/tagged` | Rebuilt by | First `GET` after a publish, ms | Rebuild CPU, µs | 64 readers: rebuild equivalents |
|---|---|---|---|---|---|---|
| putnami-web | `minimal` | 4 of 4 | first `GET` | 24.62 | 6215 | 1.25 |
| astro-bun | `default` | 2 of 4 | first `GET` | 23.65 | 5535 | 33.2 |
| waku-bun | `default` | 0 of 4 | first `GET` | 49.54 | 6746 | 5.0 |
| next-bun | `minimal` | 0 of 4 | first `GET` | 73.43 | 58502 | 0.69 |
| next-cc-bun | `minimal` | 0 of 4 | first `GET` | 127.58 | 113004 | 0.73 |
| next-pages-bun | `minimal` | 0 of 4 | `POST` | 1.01 | 8164 | 2.86 |

The rebuild equivalents are about 1 when the framework rebuilds once for all readers, and up to 64 when it rebuilds once per reader ([web/SPEC.md](../../web/SPEC.md)). react-router-bun, tanstack-start-bun and vike-bun render `/tagged` on each request (`/isr` is 25 to 80 ms old): they have no rebuild to share, so the table leaves them out. `summary.md` has every profile, and `default` sends `304` on the pages of next-bun, next-cc-bun and next-pages-bun.

## Where Putnami loses

1. **Client JavaScript.** putnami-web sends 108.3 KiB gzip of JavaScript on A `/`, 43.1 KiB more than react-floor, which hydrates the same page. It is fifth of the eight framework subjects that serve that page: astro-bun sends 0, waku-bun 85.2, vike-bun 95.5 and tanstack-start-bun 107.3.
2. **The framework's own cost.** On A `/`, putnami-web `minimal` uses 70 µs per request against 28 µs for React alone: 42 µs of framework, 2.5 times the floor. Its peak rate there is 14,337 requests/s against 35,628. On B `/user/live`, it uses 342 µs against 213 µs.
3. **Latency on A `/table/1000` at a fixed rate.** At 18 requests/s, putnami-web `minimal` answers in 5.14 ms at the 99th percentile, against 3.76 ms for astro-bun and 3.49 ms for react-floor (KPI `latency_p99`, scenario `fixed-rate`). It uses 10 % less CPU time per request than astro-bun on that page.
4. **Memory under load.** On B `/user/live`, putnami-web `minimal` holds 124 MiB, against 65 MiB for tanstack-start-bun, 79 MiB for astro-bun, 91 MiB for vike-bun and 107 MiB for react-router-bun. On A `/table/1000`, it holds 91 MiB, against 81 MiB for vike-bun and 90 MiB for tanstack-start-bun (KPI `memory_under_load`, scenario `runtime`).
5. **Uncompressed HTML.** putnami-web sends its HTML uncompressed in every profile: 53,944 bytes on B `/static`, which gzip makes 7,830. In `default`, next-bun and next-pages-bun send their HTML gzipped, react-router-bun and vike-bun with Brotli: on the same page, next-bun sends 29,406 bytes for 247,211 of HTML (parity probe, `parity/`).
6. **The rebuild after a publish.** putnami-web rebuilds `/tagged` once for 64 readers, but the rebuild costs 6215 µs of CPU time, against 5535 µs for astro-bun and 2818 µs for react-floor.

## Deviations from the method

1. **Vike `/stream` is invalid under load.** In `runtime`, every sampled body has the wrong shape: 5 passes, 5 rounds. The answer has status `200` and the Suspense fallback, `<p>Loading</p>`, without the 50 entries. The cause is the one of [2026-12-07-web-reference](../2026-12-07-web-reference/README.md#deviations-from-the-method): react-streaming 0.4.28 counts suspended renders across the whole process, and throws "Infinite loop detected" past 1,000 renders in 30 s. Vike `/stream` is valid in `timing`, one request at a time: last byte at 21.48 ms (21.39-21.59).
2. **React Router B `/static` is invalid at its fixed rate.** In `fixed-rate`, react-router-bun `minimal` answers 41.0 to 48.1 requests/s of the 89 the page runs at: 3 passes, 3 rounds. The page costs it 20.9 ms of CPU time per request, so one CPU serves about 48 requests/s. The fixed rates are those of `web/SPEC.md`, the same in every campaign of spec version 1.
3. **wrk has no version in the manifest.** wrk prints no version number, so the manifest records its banner. It comes from the Alpine 3.22 package of the tools image (`web/harness/tools/Dockerfile`).
4. **The VMs' run logs are not here.** They hold the operator's account paths and no measure. `passes.csv` gives each pass, its duration and its exit status.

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
