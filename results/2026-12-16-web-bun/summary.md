# Summary of 2026-12-16-web-bun

5 VMs, one A/A test each:

- r1 (browser, cache-behavior, fixed-rate, runtime, runtime-quota, startup, timing; rounds 1): A/A 10 valid passes of 10, gap between A and B 0.10% (at most 3%): passed, spread 1.85%
- r2 (browser, cache-behavior, fixed-rate, runtime, runtime-quota, startup, timing; rounds 2): A/A 10 valid passes of 10, gap between A and B 0.05% (at most 3%): passed, spread 1.28%
- r3 (browser, cache-behavior, fixed-rate, runtime, runtime-quota, startup, timing; rounds 3): A/A 10 valid passes of 10, gap between A and B 0.05% (at most 3%): passed, spread 3.48%
- r4 (runtime, runtime-quota, startup; rounds 4): A/A 10 valid passes of 10, gap between A and B 0.57% (at most 3%): passed, spread 3.80%
- r5 (runtime, runtime-quota, startup; rounds 5): A/A 10 valid passes of 10, gap between A and B 0.18% (at most 3%): passed, spread 3.29%

Parity: astro-bun-default-cache ok, astro-bun-default-render ok, next-bun-default-cache ok, next-bun-default-render ok, next-bun-minimal-cache ok, next-bun-minimal-render ok, next-cc-bun-default-cache ok, next-cc-bun-minimal-cache ok, next-pages-bun-default-cache ok, next-pages-bun-default-render ok, next-pages-bun-minimal-cache ok, next-pages-bun-minimal-render ok, putnami-web-bare-cache ok, putnami-web-bare-render ok, putnami-web-default-cache ok, putnami-web-default-render ok, putnami-web-minimal-cache ok, putnami-web-minimal-render ok, react-floor-default-cache ok, react-floor-default-render ok, react-router-bun-default-cache ok, react-router-bun-default-render ok, react-router-bun-minimal-cache ok, react-router-bun-minimal-render ok, tanstack-start-bun-default-cache ok, tanstack-start-bun-default-render ok, vike-bun-default-cache ok, vike-bun-default-render ok, vike-bun-minimal-cache ok, vike-bun-minimal-render ok, waku-bun-default-cache ok, waku-bun-default-render ok

## parity probe (report only)

Pages of the parity check that send each header; compressed: the Content-Encoding a browser's Accept-Encoding gets; scripts encoded unasked: scripts sent compressed to a request with no Accept-Encoding.

| check | etag | x-powered-by | set-cookie | security headers | HEAD / | OPTIONS / | compressed | scripts encoded unasked | log lines per request |
|---|---|---|---|---|---|---|---|---|---|
| astro-bun-default-cache | 2/8 | 0/8 | 0/8 | 0/8 | 200 | 200 | none | 0 | 0.0 |
| astro-bun-default-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 200 | none | 0 | 0.0 |
| next-bun-default-cache | 4/8 | 8/8 | 0/8 | 0/8 | 200 | 405 | gzip | 0 | 0.0 |
| next-bun-default-render | 0/5 | 5/5 | 0/5 | 0/5 | 200 | 400 | gzip | 0 | 0.0 |
| next-bun-minimal-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 405 | none | 0 | 0.0 |
| next-bun-minimal-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 400 | none | 0 | 0.0 |
| next-cc-bun-default-cache | 3/8 | 8/8 | 0/8 | 0/8 | 200 | 405 | gzip | 0 | 0.0 |
| next-cc-bun-minimal-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 405 | none | 0 | 0.0 |
| next-pages-bun-default-cache | 8/8 | 8/8 | 0/8 | 0/8 | 200 | 405 | gzip | 0 | 0.0 |
| next-pages-bun-default-render | 5/5 | 5/5 | 0/5 | 0/5 | 200 | 400 | gzip | 0 | 0.0 |
| next-pages-bun-minimal-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 405 | none | 0 | 0.0 |
| next-pages-bun-minimal-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 400 | none | 0 | 0.0 |
| putnami-web-bare-cache | 4/8 | 0/8 | 0/8 | 0/8 | 404 | 404 | none | 0 | 0.0 |
| putnami-web-bare-render | 0/5 | 0/5 | 0/5 | 0/5 | 404 | 404 | none | 0 | 0.0 |
| putnami-web-default-cache | 4/8 | 0/8 | 8/8 | 8/8 | 200 | 204 | br | 0 | 0.0 |
| putnami-web-default-render | 0/5 | 0/5 | 5/5 | 5/5 | 200 | 204 | br | 0 | 0.0 |
| putnami-web-minimal-cache | 4/8 | 0/8 | 0/8 | 0/8 | 200 | 204 | none | 0 | 0.0 |
| putnami-web-minimal-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 204 | none | 0 | 0.0 |
| react-floor-default-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 405 | none | 0 | 0.0 |
| react-floor-default-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 200 | none | 0 | 0.0 |
| react-router-bun-default-cache | 1/8 | 0/8 | 0/8 | 0/8 | 200 | 405 | br | 0 | 0.45 |
| react-router-bun-default-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 405 | br | 0 | 0.67 |
| react-router-bun-minimal-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 405 | none | 0 | 0.17 |
| react-router-bun-minimal-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 405 | none | 0 | 0.28 |
| tanstack-start-bun-default-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 200 | none | 0 | 0.0 |
| tanstack-start-bun-default-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 200 | none | 0 | 0.0 |
| vike-bun-default-cache | 2/8 | 0/8 | 0/8 | 0/8 | 200 | 200 | br | 0 | 0.0 |
| vike-bun-default-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 200 | none | 0 | 0.0 |
| vike-bun-minimal-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 200 | none | 0 | 0.0 |
| vike-bun-minimal-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 200 | none | 0 | 0.0 |
| waku-bun-default-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 200 | none | 0 | 0.0 |
| waku-bun-default-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 200 | none | 0 | 0.0 |

## part A, runtime: cpu_per_request, median (min-max)

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 61 (61-65) | 114 (113-120) | 415 (409-450) | 2248 (2184-2418) | 247 (243-272) | 253 (250-268) |
| next-bun | minimal | 173 (172-184) | 993 (988-1158) | 2441 (2388-2743) | 15632 (15602-17371) | 1280 (1257-1447) | 1308 (1293-1460) |
| next-cc-bun | minimal | - | - | - | - | - | - |
| next-pages-bun | minimal | 149 (144-150) | 474 (462-509) | 788 (765-847) | 2544 (2494-2754) | 497 (489-545) | 393 (378-437) |
| putnami-web | minimal | 9 (9-10) | 51 (50-53) | 279 (274-290) | 1944 (1910-2045) | 78 (76-81) | 144 (144-167) |
| react-floor | default | 8 (7-8) | 28 (26-29) | 224 (219-229) | 1959 (1887-2042) | 46 (44-48) | 88 (88-98) |
| react-router-bun | minimal | 75 (73-76) | 814 (808-838) | 2955 (2878-3059) | 21544 (20364-23474) | 1216 (1173-1267) | 1486 (1450-1602) |
| tanstack-start-bun | default | 18 (18-19) | 180 (174-191) | 568 (560-591) | 2881 (2808-3046) | 286 (275-303) | 385 (375-419) |
| vike-bun | minimal | 46 (45-47) | 372 (361-392) | 911 (895-951) | 4551 (4468-4844) | 452 (450-490) | 850 (840-956) |
| waku-bun | default | 32 (32-34) | 444 (434-476) | 1583 (1570-1749) | 12381 (12117-14104) | 585 (571-647) | 780 (774-841) |

## part A, runtime: peak_rps, median (min-max)

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 16432 (15498-16510) | 8757 (8338-8858) | 2408 (2224-2441) | 445 (414-457) | 4047 (3675-4110) | 2943 (2853-2956) |
| next-bun | minimal | 5768 (5442-5810) | 1007 (863-1013) | 409 (364-418) | 64 (57-64) | 781 (690-796) | 764 (684-773) |
| next-cc-bun | minimal | - | - | - | - | - | - |
| next-pages-bun | minimal | 6725 (6638-6964) | 2109 (1966-2164) | 1269 (1180-1307) | 393 (363-401) | 2013 (1835-2044) | 2251 (2085-2295) |
| putnami-web | minimal | 106333 (96032-110000) | 19680 (18846-19976) | 3582 (3448-3644) | 515 (488-523) | 12868 (12350-13221) | 2890 (2846-2904) |
| react-floor | default | 131092 (123885-134545) | 35556 (34694-38638) | 4457 (4355-4572) | 509 (490-528) | 21910 (21017-22495) | 2945 (2943-2948) |
| react-router-bun | minimal | 13401 (13109-13742) | 1228 (1194-1237) | 337 (327-347) | 46 (43-49) | 822 (789-852) | 673 (624-690) |
| tanstack-start-bun | default | 54660 (53567-56381) | 5565 (5221-5751) | 1761 (1692-1784) | 346 (328-356) | 3491 (3297-3641) | 2362 (2223-2378) |
| vike-bun | minimal | 21700 (21111-22029) | 2691 (2551-2769) | 1097 (1051-1116) | 220 (206-223) | 2210 (2039-2221) | 1176 (1046-1189) |
| waku-bun | default | 31367 (29844-31746) | 2254 (2101-2302) | 632 (571-636) | 81 (71-82) | 1709 (1545-1749) | 1282 (1189-1292) |

## part A, runtime: memory_under_load, median (min-max)

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 55 (54-58) | 65 (64-66) | 77 (75-78) | 120 (117-123) | 78 (76-80) | 74 (73-75) |
| next-bun | minimal | 130 (130-132) | 222 (212-235) | 230 (224-237) | 472 (416-481) | 215 (210-219) | 226 (220-235) |
| next-cc-bun | minimal | - | - | - | - | - | - |
| next-pages-bun | minimal | 120 (119-125) | 150 (146-154) | 169 (168-172) | 200 (199-206) | 166 (164-167) | 161 (160-162) |
| putnami-web | minimal | 21 (21-21) | 41 (40-42) | 50 (50-51) | 88 (87-90) | 50 (46-62) | 53 (51-54) |
| react-floor | default | 19 (19-20) | 30 (29-32) | 39 (39-41) | 65 (65-67) | 34 (34-37) | 45 (44-46) |
| react-router-bun | minimal | 54 (54-54) | 106 (105-107) | 98 (95-98) | 154 (151-159) | 92 (91-95) | 100 (96-100) |
| tanstack-start-bun | default | 26 (25-27) | 65 (64-68) | 59 (59-60) | 89 (88-91) | 70 (59-72) | 69 (65-78) |
| vike-bun | minimal | 29 (29-30) | 86 (83-87) | 89 (85-94) | 80 (78-82) | 89 (82-92) | 125 (121-130) |
| waku-bun | default | 28 (27-28) | 54 (54-54) | 73 (70-73) | 221 (212-264) | 63 (59-63) | 80 (77-83) |

## part A, runtime-quota: cpu_per_request, median (min-max)

| subject | profile | / | /table/1000 |
|---|---|---|---|
| putnami-web | minimal | 52 (52-54) | 1995 (1966-2089) |
| react-floor | default | 29 (27-29) | 1975 (1954-2075) |

## part A, runtime-quota: peak_rps, median (min-max)

| subject | profile | / | /table/1000 |
|---|---|---|---|
| putnami-web | minimal | 19136 (18420-19291) | 501 (479-509) |
| react-floor | default | 34703 (34295-36932) | 506 (482-512) |

## part A, runtime-quota: memory_under_load, median (min-max)

| subject | profile | / | /table/1000 |
|---|---|---|---|
| putnami-web | minimal | 44 (43-45) | 101 (96-103) |
| react-floor | default | 31 (29-31) | 70 (69-70) |

## part A, fixed-rate: latency_p50 ms

| subject | profile | / | /table/1000 |
|---|---|---|---|
| astro-bun | default | 0.20 (0.20-0.21) | 2.36 (2.30-2.37) |
| next-bun | minimal | 1.08 (1.07-1.09) | 9.98 (9.53-11.15) |
| next-cc-bun | minimal | - | - |
| next-pages-bun | minimal | 0.43 (0.42-0.43) | 2.32 (2.29-2.35) |
| putnami-web | minimal | 0.07 (0.07-0.08) | 2.06 (2.05-2.11) |
| react-floor | default | 0.05 (0.05-0.05) | 2.01 (2.01-2.02) |
| react-router-bun | minimal | 0.93 (0.91-0.95) | 28.25 (27.94-30.86) |
| tanstack-start-bun | default | 0.21 (0.20-0.21) | 2.73 (2.70-2.84) |
| vike-bun | minimal | 0.44 (0.43-0.44) | 3.93 (3.90-4.10) |
| waku-bun | default | 1.58 (1.58-1.59) | 12.56 (12.45-13.18) |

## part A, fixed-rate: latency_p99 ms

| subject | profile | / | /table/1000 |
|---|---|---|---|
| astro-bun | default | 0.47 (0.46-0.49) | 3.63 (3.51-3.72) |
| next-bun | minimal | 52.39 (49.97-58.47) | 23.44 (19.82-27.52) |
| next-cc-bun | minimal | - | - |
| next-pages-bun | minimal | 1.70 (1.36-1.88) | 5.00 (4.36-5.75) |
| putnami-web | minimal | 0.27 (0.26-0.28) | 3.61 (3.54-3.76) |
| react-floor | default | 0.11 (0.11-0.11) | 2.79 (2.58-2.94) |
| react-router-bun | minimal | 3.92 (3.88-4.12) | 38.28 (37.21-40.13) |
| tanstack-start-bun | default | 0.49 (0.48-0.49) | 8.39 (7.45-8.67) |
| vike-bun | minimal | 1.47 (1.42-1.51) | 12.70 (12.26-14.40) |
| waku-bun | default | 3.18 (2.65-3.48) | 16.64 (16.64-17.32) |

## part A, timing: ttfb ms

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 0.70 (0.64-0.76) | 0.98 (0.94-1.26) | 1.22 (1.04-1.34) | 2.44 (2.36-2.47) | 0.76 (0.75-0.80) | 0.47 (0.47-0.50) |
| next-bun | minimal | 1.61 (1.58-1.62) | 5.39 (5.09-5.44) | 7.52 (7.08-7.66) | 11.34 (11.26-11.59) | 3.12 (3.09-3.39) | 1.91 (1.89-1.94) |
| next-cc-bun | minimal | - | - | - | - | - | - |
| next-pages-bun | minimal | 1.23 (1.23-1.27) | 2.42 (2.32-2.60) | 2.18 (2.13-2.72) | 2.62 (2.45-2.83) | 0.91 (0.90-0.93) | 20.98 (20.96-21.04) |
| putnami-web | minimal | 0.07 (0.05-0.28) | 0.44 (0.40-0.47) | 0.98 (0.95-0.98) | 1.48 (1.39-1.49) | 0.25 (0.24-0.26) | 0.32 (0.29-0.33) |
| react-floor | default | 0.24 (0.03-0.25) | 0.15 (0.14-0.15) | 0.39 (0.38-0.39) | 1.75 (1.75-1.76) | 0.11 (0.10-0.11) | 0.14 (0.13-0.20) |
| react-router-bun | minimal | 0.96 (0.89-0.98) | 3.25 (3.25-3.95) | 3.50 (3.33-3.60) | 11.56 (11.18-11.79) | 1.02 (1.00-1.02) | 0.94 (0.92-0.94) |
| tanstack-start-bun | default | 0.12 (0.11-0.13) | 0.94 (0.91-0.96) | 1.60 (1.54-1.66) | 3.46 (3.35-3.49) | 0.71 (0.71-0.72) | 0.65 (0.64-0.65) |
| vike-bun | minimal | 0.18 (0.17-0.19) | 1.94 (1.72-1.99) | 2.54 (2.38-3.23) | 4.79 (4.79-4.90) | 0.79 (0.77-0.91) | 1.75 (1.42-1.76) |
| waku-bun | default | 0.14 (0.13-0.14) | 2.83 (2.65-2.89) | 3.94 (3.57-4.02) | 12.98 (12.76-13.40) | 1.89 (1.87-1.89) | 1.79 (1.78-1.81) |

## part A, timing: first_content ms

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 0.70 (0.64-0.76) | 0.98 (0.94-1.26) | 1.22 (1.04-1.34) | 2.44 (2.36-2.47) | 0.96 (0.93-0.96) | 0.47 (0.47-0.50) |
| next-bun | minimal | 1.61 (1.58-1.62) | 5.39 (5.09-5.44) | 7.52 (7.08-7.66) | 11.34 (11.26-11.59) | 3.12 (3.09-3.39) | 1.91 (1.89-1.94) |
| next-cc-bun | minimal | - | - | - | - | - | - |
| next-pages-bun | minimal | 1.23 (1.23-1.27) | 2.42 (2.32-2.60) | 2.18 (2.13-2.72) | 2.62 (2.45-2.83) | 0.91 (0.90-0.93) | 20.98 (20.96-21.04) |
| putnami-web | minimal | 0.07 (0.05-0.28) | 0.44 (0.40-0.47) | 0.98 (0.95-0.98) | 2.08 (2.04-2.09) | 0.25 (0.24-0.26) | 0.32 (0.29-0.33) |
| react-floor | default | 0.24 (0.03-0.25) | 0.15 (0.14-0.15) | 0.39 (0.38-0.39) | 1.75 (1.75-1.76) | 0.11 (0.10-0.11) | 0.14 (0.13-0.20) |
| react-router-bun | minimal | 0.96 (0.89-0.98) | 4.08 (3.96-4.30) | 5.36 (5.31-5.80) | 21.19 (20.99-21.96) | 1.40 (1.38-1.42) | 1.16 (1.13-1.17) |
| tanstack-start-bun | default | 0.12 (0.11-0.13) | 0.94 (0.91-0.96) | 1.60 (1.54-1.66) | 3.46 (3.35-3.49) | 0.71 (0.71-0.72) | 0.65 (0.64-0.65) |
| vike-bun | minimal | 0.18 (0.17-0.19) | 1.94 (1.72-1.99) | 2.54 (2.38-3.23) | 4.79 (4.79-4.90) | 0.79 (0.77-0.91) | 1.75 (1.42-1.76) |
| waku-bun | default | 0.14 (0.13-0.14) | 2.83 (2.65-2.89) | 3.94 (3.57-4.02) | 12.98 (12.76-13.40) | 1.89 (1.87-1.89) | 1.79 (1.78-1.81) |

## part A, timing: last_byte ms

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 0.73 (0.69-0.80) | 1.03 (0.98-1.30) | 1.27 (1.11-1.39) | 2.62 (2.47-2.66) | 0.97 (0.93-0.98) | 20.72 (20.62-20.72) |
| next-bun | minimal | 1.66 (1.64-1.66) | 5.41 (5.10-5.45) | 7.60 (7.22-7.86) | 11.92 (11.68-12.04) | 3.13 (3.10-3.42) | 21.40 (21.28-21.56) |
| next-cc-bun | minimal | - | - | - | - | - | - |
| next-pages-bun | minimal | 1.29 (1.26-1.35) | 2.49 (2.47-2.65) | 2.40 (2.39-3.31) | 2.77 (2.62-2.99) | 0.94 (0.94-0.96) | 20.99 (20.97-21.05) |
| putnami-web | minimal | 0.08 (0.06-0.30) | 0.45 (0.42-0.48) | 1.00 (0.99-1.00) | 2.17 (2.12-2.17) | 0.26 (0.25-0.27) | 21.51 (21.39-21.52) |
| react-floor | default | 0.25 (0.04-0.26) | 0.16 (0.15-0.16) | 0.40 (0.40-0.40) | 1.89 (1.89-1.91) | 0.12 (0.11-0.12) | 21.24 (21.23-21.44) |
| react-router-bun | minimal | 0.99 (0.92-1.03) | 4.09 (3.97-4.31) | 5.40 (5.34-5.85) | 21.65 (21.53-22.34) | 1.41 (1.39-1.44) | 23.00 (22.87-23.05) |
| tanstack-start-bun | default | 0.13 (0.12-0.14) | 0.95 (0.92-0.97) | 1.61 (1.55-1.75) | 3.66 (3.50-3.68) | 0.73 (0.73-0.74) | 21.54 (21.52-21.62) |
| vike-bun | minimal | 0.19 (0.18-0.20) | 1.95 (1.73-2.00) | 2.56 (2.41-3.24) | 4.94 (4.92-5.06) | 0.80 (0.78-0.92) | 21.38 (21.30-21.65) |
| waku-bun | default | 0.15 (0.14-0.16) | 2.84 (2.66-2.90) | 3.99 (3.62-4.07) | 13.39 (13.22-13.86) | 1.90 (1.88-1.90) | 22.82 (22.79-22.98) |

## part B, runtime: cpu_per_request, median (min-max)

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 54 (54-55) | 83 (83-86) | 130 (128-139) | 133 (132-135) | 505 (498-571) | 496 (483-553) |
| next-bun | minimal | 155 (153-159) | 386 (315-398) | 238 (231-251) | 281 (265-296) | 3046 (3007-3401) | 2675 (2646-3007) |
| next-cc-bun | minimal | 159 (153-161) | 386 (321-400) | 18335 (17891-19915) | 267 (258-272) | 4136 (4037-4734) | 3227 (3165-3601) |
| next-pages-bun | minimal | 76 (74-80) | 493 (271-507) | 174 (161-201) | 686 (183-722) | 732 (732-915) | 733 (705-878) |
| putnami-web | minimal | 18 (18-20) | 32 (31-32) | 28 (27-28) | 27 (26-28) | 23 (22-24) | 292 (288-338) |
| react-floor | default | 9 (8-10) | 20 (19-20) | 20 (20-21) | 20 (20-20) | 13 (12-14) | 210 (203-225) |
| react-router-bun | minimal | 56 (55-59) | 20580 (19840-22689) | 20964 (19445-23247) | 21373 (20709-24026) | 3300 (3131-3579) | 3202 (3055-3435) |
| tanstack-start-bun | default | 177 (173-187) | 2824 (2788-3032) | 2836 (2736-3039) | 2844 (2807-3046) | 576 (567-631) | 567 (556-614) |
| vike-bun | minimal | 68 (67-74) | 164 (163-173) | 5271 (5089-5644) | 5097 (4975-5543) | 950 (929-1044) | 915 (900-1013) |
| waku-bun | default | 57 (56-65) | 98 (97-101) | 15455 (14824-17404) | 15175 (14982-17396) | 1790 (1757-2087) | 1453 (1414-1747) |

## part B, runtime: peak_rps, median (min-max)

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 18412 (18064-18588) | 12021 (11640-12090) | 7671 (7205-7800) | 7527 (7382-7599) | 1414 (1326-1427) | 1413 (1321-1437) |
| next-bun | minimal | 6426 (6308-6554) | 2585 (2510-3168) | 4191 (3983-4326) | 3557 (3374-3768) | 327 (294-332) | 374 (333-378) |
| next-cc-bun | minimal | 6278 (6176-6533) | 2585 (2492-3107) | 55 (50-56) | 3748 (3673-3872) | 242 (211-248) | 310 (278-316) |
| next-pages-bun | minimal | 13212 (12522-13529) | 2024 (1971-3692) | 5740 (4975-6195) | 1456 (1385-5451) | 1335 (1077-1338) | 1331 (1121-1388) |
| putnami-web | minimal | 54296 (49990-55157) | 31682 (31480-31954) | 36181 (35876-36682) | 37366 (36197-38036) | 42844 (41074-44743) | 2647 (2410-2682) |
| react-floor | default | 117089 (103837-119348) | 50265 (50046-51716) | 49860 (48299-50280) | 49271 (48971-50197) | 77011 (73266-82993) | 2883 (2786-2890) |
| react-router-bun | minimal | 17928 (16811-18233) | 47 (44-50) | 48 (43-50) | 46 (41-48) | 284 (266-298) | 289 (272-302) |
| tanstack-start-bun | default | 5644 (5340-5777) | 350 (328-358) | 350 (326-355) | 351 (328-355) | 1706 (1551-1746) | 1739 (1592-1783) |
| vike-bun | minimal | 14718 (13534-14849) | 6099 (5768-6106) | 188 (176-195) | 192 (179-197) | 1020 (941-1037) | 1059 (959-1073) |
| waku-bun | default | 17521 (15398-17901) | 10139 (9844-10277) | 65 (57-67) | 66 (57-67) | 558 (479-569) | 687 (572-706) |

## part B, runtime: memory_under_load, median (min-max)

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 49 (49-50) | 60 (60-62) | 66 (65-69) | 62 (61-64) | 82 (82-87) | 79 (79-83) |
| next-bun | minimal | 134 (132-136) | 162 (154-164) | 174 (166-192) | 169 (164-170) | 274 (274-280) | 277 (274-278) |
| next-cc-bun | minimal | 141 (139-145) | 166 (162-168) | 464 (450-607) | 317 (294-354) | 311 (307-328) | 312 (307-335) |
| next-pages-bun | minimal | 122 (116-127) | 140 (132-148) | 148 (144-153) | 150 (145-153) | 174 (170-183) | 182 (174-186) |
| putnami-web | minimal | 25 (24-27) | 22 (22-22) | 35 (33-36) | 24 (23-24) | 70 (70-71) | 105 (104-109) |
| react-floor | default | 22 (19-22) | 15 (14-16) | 29 (28-29) | 19 (18-19) | 32 (32-34) | 53 (50-54) |
| react-router-bun | minimal | 53 (52-58) | 159 (146-213) | 195 (191-268) | 162 (155-185) | 118 (116-126) | 100 (98-104) |
| tanstack-start-bun | default | 68 (65-69) | 97 (96-98) | 96 (96-97) | 97 (95-98) | 67 (65-69) | 66 (63-67) |
| vike-bun | minimal | 27 (26-27) | 49 (47-53) | 78 (77-78) | 79 (79-81) | 86 (86-88) | 85 (84-86) |
| waku-bun | default | 24 (24-25) | 35 (31-38) | 300 (288-336) | 260 (250-276) | 136 (135-137) | 128 (126-134) |

## part B, fixed-rate: latency_p50 ms

| subject | profile | /static |
|---|---|---|
| astro-bun | default | 0.54 (0.46-0.55) |
| next-bun | minimal | 0.73 (0.66-0.75) |
| next-cc-bun | minimal | 0.74 (0.67-0.75) |
| next-pages-bun | minimal | 0.66 (0.57-0.66) |
| putnami-web | minimal | 0.42 (0.33-0.43) |
| react-floor | default | 0.34 (0.28-0.35) |
| react-router-bun | minimal | 60.79 (59.56-63.43) |
| tanstack-start-bun | default | 22.88 (22.86-23.13) |
| vike-bun | minimal | 0.61 (0.59-0.62) |
| waku-bun | default | 0.51 (0.48-0.51) |

## part B, fixed-rate: latency_p99 ms

| subject | profile | /static |
|---|---|---|
| astro-bun | default | 1.46 (1.04-1.53) |
| next-bun | minimal | 1.62 (1.18-1.94) |
| next-cc-bun | minimal | 1.36 (1.23-1.60) |
| next-pages-bun | minimal | 1.05 (0.98-1.06) |
| putnami-web | minimal | 0.84 (0.61-0.92) |
| react-floor | default | 0.56 (0.51-0.58) |
| react-router-bun | minimal | 78.33 (73.34-80.13) |
| tanstack-start-bun | default | 29.98 (29.61-30.06) |
| vike-bun | minimal | 0.93 (0.92-1.14) |
| waku-bun | default | 0.93 (0.78-1.05) |

## part B, timing: ttfb ms

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 0.41 (0.41-0.41) | 0.34 (0.34-0.35) | 0.45 (0.43-0.47) | 0.40 (0.39-0.41) | 21.56 (21.41-21.86) | 21.18 (21.16-21.23) |
| next-bun | minimal | 0.95 (0.92-1.01) | 0.80 (0.79-0.83) | 0.71 (0.70-0.72) | 0.61 (0.61-0.62) | 7.44 (7.43-8.19) | 23.43 (23.26-23.61) |
| next-cc-bun | minimal | 0.88 (0.88-0.95) | 0.81 (0.79-0.84) | 1.53 (1.44-1.56) | 0.63 (0.63-0.63) | 1.55 (1.43-1.55) | 1.08 (1.08-1.12) |
| next-pages-bun | minimal | 0.61 (0.60-0.64) | 1.06 (1.01-1.25) | 0.66 (0.66-0.71) | 0.53 (0.52-0.53) | 21.84 (21.81-21.93) | 21.44 (21.39-21.56) |
| putnami-web | minimal | 0.10 (0.09-0.19) | 0.10 (0.09-0.10) | 0.09 (0.09-0.30) | 0.09 (0.08-0.29) | 0.10 (0.09-0.16) | 21.00 (20.98-21.09) |
| react-floor | default | 0.22 (0.03-0.26) | 0.09 (0.07-0.24) | 0.24 (0.07-0.24) | 0.24 (0.08-0.24) | 0.05 (0.04-0.27) | 20.58 (20.52-20.61) |
| react-router-bun | minimal | 0.53 (0.53-0.54) | 32.19 (32.01-32.60) | 31.96 (31.96-32.53) | 30.75 (29.96-31.27) | 21.95 (21.91-22.14) | 21.90 (21.89-22.07) |
| tanstack-start-bun | default | 0.91 (0.90-0.91) | 23.59 (23.50-23.82) | 23.34 (23.23-23.41) | 22.95 (22.90-23.17) | 21.05 (21.00-21.18) | 21.00 (20.91-21.07) |
| vike-bun | minimal | 0.17 (0.17-0.17) | 0.32 (0.30-0.36) | 26.42 (26.41-26.61) | 25.60 (25.54-25.93) | 21.45 (21.45-21.55) | 21.31 (21.28-21.41) |
| waku-bun | default | 0.10 (0.10-0.10) | 0.13 (0.12-0.13) | 16.19 (15.63-17.99) | 16.13 (15.97-16.48) | 2.89 (2.85-2.93) | 24.66 (24.56-24.74) |

## part B, timing: first_content ms

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 0.41 (0.41-0.41) | 0.34 (0.34-0.35) | 0.45 (0.43-0.47) | 0.40 (0.39-0.41) | 21.56 (21.41-21.86) | 21.18 (21.16-21.23) |
| next-bun | minimal | 0.95 (0.92-1.01) | 0.80 (0.79-0.83) | 0.71 (0.70-0.72) | 0.61 (0.61-0.62) | 7.44 (7.43-8.19) | 23.43 (23.26-23.61) |
| next-cc-bun | minimal | 0.88 (0.88-0.95) | 0.81 (0.79-0.84) | 19.53 (18.97-22.56) | 0.63 (0.63-0.63) | 7.30 (7.08-7.42) | 24.74 (24.69-24.88) |
| next-pages-bun | minimal | 0.61 (0.60-0.64) | 1.06 (1.01-1.25) | 0.66 (0.66-0.71) | 0.53 (0.52-0.53) | 21.84 (21.81-21.93) | 21.44 (21.39-21.56) |
| putnami-web | minimal | 0.10 (0.09-0.19) | 0.10 (0.09-0.10) | 0.09 (0.09-0.30) | 0.09 (0.08-0.29) | 0.10 (0.09-0.16) | 21.03 (21.01-21.13) |
| react-floor | default | 0.22 (0.03-0.26) | 0.09 (0.07-0.24) | 0.24 (0.07-0.24) | 0.24 (0.08-0.24) | 0.05 (0.04-0.27) | 20.58 (20.52-20.61) |
| react-router-bun | minimal | 0.53 (0.53-0.54) | 42.37 (42.00-42.87) | 41.11 (41.03-41.89) | 41.50 (41.10-42.62) | 23.39 (23.19-23.53) | 23.25 (23.15-23.45) |
| tanstack-start-bun | default | 0.91 (0.90-0.91) | 23.59 (23.50-23.82) | 23.34 (23.23-23.41) | 22.95 (22.90-23.17) | 21.05 (21.00-21.18) | 21.00 (20.91-21.07) |
| vike-bun | minimal | 0.17 (0.17-0.17) | 0.35 (0.32-0.38) | 26.42 (26.41-26.61) | 25.60 (25.54-25.93) | 21.45 (21.45-21.55) | 21.31 (21.28-21.41) |
| waku-bun | default | 0.11 (0.11-0.11) | 0.15 (0.15-0.16) | 16.19 (15.63-17.99) | 16.13 (15.97-16.48) | 2.89 (2.85-2.93) | 24.66 (24.56-24.74) |

## part B, timing: last_byte ms

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 0.43 (0.43-0.45) | 0.42 (0.40-0.45) | 0.55 (0.52-0.56) | 0.48 (0.47-0.49) | 21.66 (21.48-21.93) | 21.25 (21.21-21.30) |
| next-bun | minimal | 0.99 (0.95-1.05) | 1.23 (1.23-1.24) | 1.13 (1.12-1.14) | 1.02 (1.01-1.03) | 7.87 (7.50-8.25) | 23.52 (23.32-23.64) |
| next-cc-bun | minimal | 0.94 (0.92-1.01) | 1.22 (1.21-1.36) | 21.50 (20.04-23.31) | 1.03 (1.03-1.04) | 7.40 (7.24-7.58) | 24.78 (24.72-24.92) |
| next-pages-bun | minimal | 0.62 (0.61-0.65) | 1.22 (1.15-1.41) | 0.81 (0.80-0.86) | 0.68 (0.67-0.68) | 21.85 (21.83-21.96) | 21.46 (21.40-21.59) |
| putnami-web | minimal | 0.11 (0.10-0.20) | 0.14 (0.13-0.14) | 0.13 (0.13-0.38) | 0.13 (0.12-0.38) | 0.12 (0.11-0.17) | 21.04 (21.02-21.15) |
| react-floor | default | 0.23 (0.04-0.27) | 0.12 (0.10-0.31) | 0.32 (0.10-0.32) | 0.32 (0.11-0.32) | 0.07 (0.05-0.28) | 20.59 (20.53-20.63) |
| react-router-bun | minimal | 0.56 (0.55-0.58) | 42.98 (42.50-43.42) | 41.50 (41.44-42.42) | 41.86 (41.46-43.05) | 23.42 (23.24-23.56) | 23.29 (23.18-23.49) |
| tanstack-start-bun | default | 0.92 (0.92-0.94) | 23.77 (23.65-23.98) | 23.48 (23.38-23.57) | 23.11 (23.05-23.33) | 21.09 (21.05-21.22) | 21.05 (20.95-21.11) |
| vike-bun | minimal | 0.18 (0.18-0.18) | 0.49 (0.47-0.56) | 26.56 (26.56-26.77) | 25.75 (25.66-26.08) | 21.47 (21.46-21.57) | 21.33 (21.30-21.43) |
| waku-bun | default | 0.12 (0.12-0.12) | 0.55 (0.54-0.56) | 16.73 (16.61-18.39) | 16.54 (16.38-16.93) | 2.95 (2.90-2.97) | 24.70 (24.59-24.77) |

## part A, from React to the defaults: runtime cpu_per_request µs, median (min-max)

| subject | step | / | /table/1000 |
|---|---|---|---|
| next-bun | react-floor default | 28 (26-29) | 1959 (1887-2042) |
| next-bun | next-bun minimal | 993 (988-1158) | 15632 (15602-17371) |
| next-bun | next-bun default | 1010 (990-1162) | 15796 (15602-16692) |
| next-pages-bun | react-floor default | 28 (26-29) | 1959 (1887-2042) |
| next-pages-bun | next-pages-bun minimal | 474 (462-509) | 2544 (2494-2754) |
| next-pages-bun | next-pages-bun default | 470 (456-495) | 2692 (2666-2919) |
| putnami-web | react-floor default | 28 (26-29) | 1959 (1887-2042) |
| putnami-web | putnami-web bare | 51 (50-53) | 1948 (1920-2065) |
| putnami-web | putnami-web minimal | 51 (50-53) | 1944 (1910-2045) |
| putnami-web | putnami-web default | 72 (70-74) | 2038 (2003-2174) |
| react-router-bun | react-floor default | 28 (26-29) | 1959 (1887-2042) |
| react-router-bun | react-router-bun minimal | 814 (808-838) | 21544 (20364-23474) |
| react-router-bun | react-router-bun default | 892 (869-915) | 20880 (19802-22282) |
| vike-bun | react-floor default | 28 (26-29) | 1959 (1887-2042) |
| vike-bun | vike-bun minimal | 372 (361-392) | 4551 (4468-4844) |
| vike-bun | vike-bun default | 364 (355-387) | 4572 (4452-4840) |

## part A, price of the defaults: runtime cpu_per_request µs, difference of the medians

| subject | profiles | / | /table/1000 |
|---|---|---|---|
| next-bun | default − minimal | +17 | +164 |
| next-pages-bun | default − minimal | -4 | +149 |
| putnami-web | default − minimal | +21 | +95 |
| putnami-web | minimal − bare | -0 | -4 |
| react-router-bun | default − minimal | +77 | -664 |
| vike-bun | default − minimal | -8 | +20 |

## part B, from React to the defaults: runtime cpu_per_request µs, median (min-max)

| subject | step | /static | /user/live |
|---|---|---|---|
| next-bun | react-floor default | 20 (19-20) | 210 (203-225) |
| next-bun | next-bun minimal | 386 (315-398) | 2675 (2646-3007) |
| next-bun | next-bun default | 1004 (973-1013) | 2837 (2706-3217) |
| next-cc-bun | react-floor default | 20 (19-20) | 210 (203-225) |
| next-cc-bun | next-cc-bun minimal | 386 (321-400) | 3227 (3165-3601) |
| next-cc-bun | next-cc-bun default | 1007 (973-1011) | 3439 (3411-3946) |
| next-pages-bun | react-floor default | 20 (19-20) | 210 (203-225) |
| next-pages-bun | next-pages-bun minimal | 493 (271-507) | 733 (705-878) |
| next-pages-bun | next-pages-bun default | 453 (435-463) | 680 (663-783) |
| putnami-web | react-floor default | 20 (19-20) | 210 (203-225) |
| putnami-web | putnami-web bare | 31 (31-33) | 313 (306-342) |
| putnami-web | putnami-web minimal | 32 (31-32) | 292 (288-338) |
| putnami-web | putnami-web default | 40 (39-40) | 352 (348-388) |
| react-router-bun | react-floor default | 20 (19-20) | 210 (203-225) |
| react-router-bun | react-router-bun minimal | 20580 (19840-22689) | 3202 (3055-3435) |
| react-router-bun | react-router-bun default | 21487 (20199-22356) | 3351 (3187-3508) |
| vike-bun | react-floor default | 20 (19-20) | 210 (203-225) |
| vike-bun | vike-bun minimal | 164 (163-173) | 915 (900-1013) |
| vike-bun | vike-bun default | 165 (164-173) | 951 (941-1045) |

## part B, price of the defaults: runtime cpu_per_request µs, difference of the medians

| subject | profiles | /static | /user/live |
|---|---|---|---|
| next-bun | default − minimal | +618 | +162 |
| next-cc-bun | default − minimal | +620 | +212 |
| next-pages-bun | default − minimal | -39 | -53 |
| putnami-web | default − minimal | +8 | +60 |
| putnami-web | minimal − bare | +1 | -21 |
| react-router-bun | default − minimal | +908 | +150 |
| vike-bun | default − minimal | +1 | +35 |

## browser, median of the rounds

Compare the pages of one class at a time (web/SPEC.md, "Page classes").

| class | page | subject | profile | lcp ms | tbt ms | html KiB gzip | js KiB gzip | hydrated |
|---|---|---|---|---|---|---|---|---|
| per request | render:/ | astro-bun | default | 40 (40-44) | 0 (0-0) | 0.4 (0.4-0.4) | 0.0 (0.0-0.0) | - |
| per request | render:/ | next-bun | minimal | 72 (64-76) | 68 (62-68) | 1.5 (1.5-1.5) | 133.5 (133.5-133.5) | - |
| per request | render:/ | next-pages-bun | minimal | 56 (52-56) | 42 (0-44) | 0.8 (0.8-0.8) | 116.0 (116.0-116.0) | - |
| per request | render:/ | putnami-web | minimal | 48 (44-52) | 0 (0-0) | 0.5 (0.5-0.5) | 85.6 (85.6-85.6) | - |
| per request | render:/ | react-floor | default | 44 (44-44) | 0 (0-0) | 0.4 (0.4-0.4) | 65.2 (65.2-65.2) | - |
| per request | render:/ | react-router-bun | minimal | 64 (56-64) | 6 (6-8) | 1.9 (1.9-1.9) | 112.7 (112.7-112.7) | - |
| per request | render:/ | tanstack-start-bun | default | 48 (48-48) | 0 (0-0) | 0.9 (0.9-0.9) | 107.2 (107.2-107.2) | - |
| per request | render:/ | vike-bun | minimal | 52 (52-52) | 13 (13-15) | 0.6 (0.6-0.6) | 92.3 (92.3-92.3) | - |
| per request | render:/ | waku-bun | default | 56 (56-64) | 0 (0-0) | 1.8 (1.8-1.8) | 85.3 (85.3-85.3) | - |
| per request | render:/table/100 | astro-bun | default | 56 (56-56) | 0 (0-0) | 1.1 (1.1-1.1) | 0.0 (0.0-0.0) | - |
| per request | render:/table/100 | next-bun | minimal | 80 (80-88) | 69 (68-73) | 4.1 (4.1-4.1) | 133.5 (133.5-133.5) | - |
| per request | render:/table/100 | next-pages-bun | minimal | 68 (64-72) | 0 (0-0) | 2.4 (2.4-2.4) | 116.1 (116.1-116.1) | - |
| per request | render:/table/100 | putnami-web | minimal | 60 (60-60) | 0 (0-0) | 2.1 (2.1-2.1) | 85.7 (85.7-85.7) | - |
| per request | render:/table/100 | react-floor | default | 52 (52-56) | 0 (0-0) | 1.9 (1.9-1.9) | 65.2 (65.2-65.2) | - |
| per request | render:/table/100 | react-router-bun | minimal | 80 (76-84) | 6 (0-7) | 4.6 (4.6-4.6) | 112.8 (112.8-112.8) | - |
| per request | render:/table/100 | tanstack-start-bun | default | 64 (60-64) | 0 (0-0) | 2.7 (2.7-2.7) | 107.3 (107.3-107.3) | - |
| per request | render:/table/100 | vike-bun | minimal | 68 (64-72) | 14 (13-15) | 2.2 (2.2-2.2) | 92.4 (92.4-92.4) | - |
| per request | render:/table/100 | waku-bun | default | 72 (72-72) | 0 (0-0) | 4.5 (4.5-4.5) | 85.3 (85.3-85.3) | - |
| document | cache:/ | astro-bun | default | 40 (40-40) | 0 (0-0) | 0.3 (0.3-0.3) | 0.0 (0.0-0.0) | - |
| document | cache:/ | next-bun | minimal | 60 (52-60) | 68 (68-71) | 1.5 (1.5-1.5) | 133.5 (133.5-133.5) | - |
| document | cache:/ | next-cc-bun | minimal | 60 (56-60) | 73 (71-76) | 1.5 (1.5-1.5) | 133.9 (133.9-133.9) | - |
| document | cache:/ | next-pages-bun | minimal | 52 (48-56) | 0 (0-25) | 0.8 (0.8-0.8) | 116.1 (116.1-116.1) | - |
| document | cache:/ | putnami-web | minimal | 40 (40-40) | 0 (0-0) | 0.3 (0.3-0.3) | 0.0 (0.0-0.0) | - |
| document | cache:/ | react-floor | default | 40 (40-40) | 0 (0-0) | 0.3 (0.3-0.3) | 0.0 (0.0-0.0) | - |
| document | cache:/ | react-router-bun | minimal | 60 (56-60) | 7 (6-7) | 1.9 (1.9-1.9) | 111.9 (111.9-111.9) | - |
| document | cache:/ | tanstack-start-bun | default | 48 (44-52) | 0 (0-0) | 0.9 (0.9-0.9) | 108.9 (108.9-108.9) | - |
| document | cache:/ | vike-bun | minimal | 48 (44-48) | 14 (12-14) | 0.6 (0.6-0.6) | 92.4 (92.4-92.4) | - |
| document | cache:/ | waku-bun | default | 48 (44-48) | 0 (0-0) | 1.8 (1.8-1.8) | 85.4 (85.4-85.4) | - |
| interactive | cache:/static | astro-bun | default | 160 (156-164) | 0 (0-3) | 10.2 (10.2-10.2) | 67.5 (67.5-67.5) | yes |
| interactive | cache:/static | next-bun | minimal | 172 (172-176) | 76 (75-81) | 28.6 (28.6-28.6) | 133.8 (133.8-133.8) | yes |
| interactive | cache:/static | next-cc-bun | minimal | 176 (168-180) | 82 (81-85) | 28.6 (28.6-28.6) | 134.2 (134.2-134.2) | yes |
| interactive | cache:/static | next-pages-bun | minimal | 164 (160-172) | 3 (1-5) | 16.3 (16.3-16.3) | 116.3 (116.3-116.3) | yes |
| interactive | cache:/static | putnami-web | minimal | 156 (148-156) | 0 (0-0) | 7.7 (7.7-7.7) | 74.9 (74.9-74.9) | yes |
| interactive | cache:/static | react-floor | default | 156 (152-156) | 0 (0-0) | 7.5 (7.5-7.5) | 64.3 (64.3-64.3) | yes |
| interactive | cache:/static | react-router-bun | minimal | 160 (152-172) | 9 (8-30) | 27.3 (27.3-27.3) | 112.3 (112.3-112.3) | yes |
| interactive | cache:/static | tanstack-start-bun | default | 200 (196-200) | 23 (0-25) | 19.4 (19.4-19.4) | 109.2 (109.2-109.2) | yes |
| interactive | cache:/static | vike-bun | minimal | 156 (156-172) | 15 (14-16) | 16.2 (16.2-16.2) | 92.8 (92.8-92.8) | yes |
| interactive | cache:/static | waku-bun | default | 172 (164-180) | 0 (0-0) | 28.8 (28.8-28.8) | 85.6 (85.6-85.6) | yes |
| interactive | cache:/user/cached | astro-bun | default | 92 (92-92) | 8 (7-9) | 3.4 (3.4-3.4) | 67.5 (67.5-67.5) | yes |
| interactive | cache:/user/cached | next-bun | minimal | 88 (84-92) | 69 (0-73) | 4.2 (4.2-4.2) | 133.8 (133.8-133.8) | yes |
| interactive | cache:/user/cached | next-cc-bun | minimal | 80 (76-84) | 69 (0-73) | 4.8 (4.8-4.8) | 134.2 (134.2-134.2) | yes |
| interactive | cache:/user/cached | next-pages-bun | minimal | 92 (88-92) | 0 (0-0) | 2.5 (2.5-2.5) | 116.3 (116.3-116.3) | yes |
| interactive | cache:/user/cached | putnami-web | minimal | 60 (60-64) | 0 (0-0) | 2.2 (2.2-2.2) | 86.6 (86.6-86.6) | yes |
| interactive | cache:/user/cached | react-floor | default | 56 (56-60) | 0 (0-0) | 1.2 (1.2-1.2) | 64.3 (64.3-64.3) | yes |
| interactive | cache:/user/cached | react-router-bun | minimal | 108 (108-112) | 5 (3-7) | 4.8 (4.8-4.8) | 112.5 (112.5-112.5) | yes |
| interactive | cache:/user/cached | tanstack-start-bun | default | 84 (84-88) | 0 (0-0) | 2.9 (2.9-2.9) | 109.2 (109.2-109.2) | yes |
| interactive | cache:/user/cached | vike-bun | minimal | 92 (92-92) | 14 (12-15) | 2.3 (2.3-2.3) | 92.8 (92.8-92.8) | yes |
| interactive | cache:/user/cached | waku-bun | default | 80 (80-88) | 0 (0-0) | 4.6 (4.6-4.6) | 85.6 (85.6-85.6) | yes |

## cache-behavior, last round

Publication: the rebuild is paid by the `POST`, the first `GET` or the background; the `POST` is timed, never compared; rebuild CPU includes the `POST`; 64 readers: rebuild equivalents, about 1 for one rebuild, up to 64 for one per reader (web/SPEC.md, "Publication").

| subject | profile | wrong user | isr age p50 ms | headers of /user/cached | rebuilt by | post ms | first get ms | rebuild CPU µs | 64 readers: rebuild equivalents | 64 readers: p50 / max ms |
|---|---|---|---|---|---|---|---|---|---|---|
| astro-bun | default | 0 | 2507.81 | `` | first-get | 1.54 | 23.37 | 4158 | 40.57 | 108.93 / 209.38 |
| next-bun | default | 0 | 2740.37 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 1.95 | 70.61 | 56892 | 0.98 | 130.93 / 158.26 |
| next-bun | minimal | 0 | 2697.5 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 2.57 | 74.05 | 57524 | 0.99 | 98.78 / 118.31 |
| next-cc-bun | default | 0 | 2475.29 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 2.58 | 109.09 | 85455 | 0.9 | 159.04 / 242.88 |
| next-cc-bun | minimal | 0 | 2488.57 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 2.46 | 110.14 | 98388 | 0.93 | 125.85 / 173.57 |
| next-pages-bun | default | 0 | 2503.15 | `private, no-cache, no-store, max-age=0, must-revalidate` | post | 26.8 | 1.37 | 7230 | 1.45 | 26.34 / 65.04 |
| next-pages-bun | minimal | 0 | 2485.94 | `private, no-cache, no-store, max-age=0, must-revalidate` | post | 26.94 | 0.86 | 8158 | 2.83 | 17.48 / 48.31 |
| putnami-web | bare | 0 | 2410.85 | `private, no-cache` | first-get | 0.82 | 23.35 | 2794 | 3.05 | 31.52 / 39.35 |
| putnami-web | default | 0 | 2416.81 | `private, no-cache` | first-get | 1.01 | 23.44 | 3772 | 2.18 | 36.44 / 46.91 |
| putnami-web | minimal | 0 | 2416.13 | `private, no-cache` | first-get | 0.93 | 23.64 | 3589 | 2.7 | 32.02 / 41.95 |
| react-floor | default | 0 | 2465.79 | `` | first-get | 0.72 | 22.52 | 2355 | 3.08 | 30.97 / 38.07 |
| react-router-bun | default | 0 | 71.35 | `private, max-age=60` | first-get | 1.3 | 73.27 | 3841 | 1.78 | 1733.59 / 1942.32 |
| react-router-bun | minimal | 0 | 76.42 | `private, max-age=60` | first-get | 1.44 | 80.08 | 6818 | 3.14 | 1872.77 / 2027.07 |
| tanstack-start-bun | default | 0 | 24.36 | `private, max-age=60` | first-get | 0.86 | 23.94 | 656 | -0.94 | 129.22 / 241.26 |
| vike-bun | default | 0 | 24.99 | `no-store, max-age=0` | first-get | 0.86 | 25.71 | 768 | 8.6 | 195.11 / 386.84 |
| vike-bun | minimal | 0 | 25.67 | `no-store, max-age=0` | first-get | 0.94 | 26.11 | 1474 | 2.74 | 205.63 / 408.67 |
| waku-bun | default | 0 | 2499.95 | `` | first-get | 0.92 | 44.55 | 4722 | 8.83 | 1062.57 / 1101.27 |

## cache-behavior: the answer to If-None-Match, last round

One request per page with the `ETag` of its last answer: `304`, a full `200`, or `no etag` when the page sends none. The runtime load sends no `If-None-Match`: there, every answer is a full `200` (web/SPEC.md, "Pairs").

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 304 | 304 | no etag | no etag | no etag | no etag |
| next-bun | default | 304 | 304 | 304 | 304 | no etag | no etag |
| next-bun | minimal | no etag | no etag | no etag | no etag | no etag | no etag |
| next-cc-bun | default | 304 | 304 | no etag | 304 | no etag | no etag |
| next-cc-bun | minimal | no etag | no etag | no etag | no etag | no etag | no etag |
| next-pages-bun | default | 304 | 304 | 304 | 304 | 304 | 304 |
| next-pages-bun | minimal | no etag | no etag | no etag | no etag | no etag | no etag |
| putnami-web | bare | 304 | 304 | 304 | 304 | no etag | no etag |
| putnami-web | default | 304 | 304 | 304 | 304 | no etag | no etag |
| putnami-web | minimal | 304 | 304 | 304 | 304 | no etag | no etag |
| react-floor | default | no etag | no etag | no etag | no etag | no etag | no etag |
| react-router-bun | default | 304 | no etag | no etag | no etag | no etag | no etag |
| react-router-bun | minimal | no etag | no etag | no etag | no etag | no etag | no etag |
| tanstack-start-bun | default | no etag | no etag | no etag | no etag | no etag | no etag |
| vike-bun | default | 304 | 304 | no etag | no etag | no etag | no etag |
| vike-bun | minimal | no etag | no etag | no etag | no etag | no etag | no etag |
| waku-bun | default | no etag | no etag | no etag | no etag | no etag | no etag |

## startup, median of the rounds' medians (min-max)

| subject | profile | start_to_ready ms | start_to_first_query ms | first_request ms | memory_idle MiB |
|---|---|---|---|---|---|
| astro-bun | default | 147.8 (143.4-151.7) | 163.2 (158.4-167.4) | 15.3 (15.1-15.6) | 21.3 (21.1-22.0) |
| next-bun | minimal | 483.2 (470.9-495.6) | 551.1 (536.8-565.9) | 67.9 (65.9-70.3) | 54.1 (53.8-55.4) |
| next-cc-bun | minimal | 526.8 (511.6-539.2) | 544.9 (529.8-559.1) | 18.5 (18.2-20.1) | 51.9 (51.5-52.0) |
| next-pages-bun | minimal | 418.0 (407.7-428.6) | 448.9 (438.1-460.5) | 30.9 (30.1-31.9) | 43.5 (43.1-45.4) |
| putnami-web | minimal | 27.0 (24.8-28.1) | 32.9 (30.3-34.1) | 5.7 (5.4-6.4) | 14.4 (13.9-14.5) |
| react-floor | default | 44.5 (41.8-45.3) | 50.9 (48.3-51.9) | 6.4 (6.2-6.6) | 10.3 (10.2-10.5) |
| react-router-bun | minimal | 186.9 (181.1-188.6) | 217.7 (212.1-220.8) | 30.9 (29.8-32.3) | 24.2 (24.0-24.6) |
| tanstack-start-bun | default | 95.5 (91.7-99.4) | 116.9 (112.3-120.8) | 21.5 (20.9-21.7) | 16.2 (15.8-16.6) |
| vike-bun | minimal | 92.8 (89.9-93.8) | 176.2 (170.5-178.8) | 83.0 (80.5-85.0) | 20.4 (20.2-20.5) |
| waku-bun | default | 42.0 (40.7-44.4) | 104.1 (103.1-108.2) | 62.4 (61.0-63.9) | 15.3 (15.2-15.8) |

## invalid passes: 0


## pass durations

| kind | passes | median s | total s |
|---|---|---|---|
| setup | 5 | 34 | 169 |
| isolation | 5 | 10 | 51 |
| build | 50 | 20 | 1187 |
| aa | 5 | 271 | 1356 |
| runtime | 170 | 160 | 19392 |
| cache-behavior | 37 | 67 | 2663 |
| timing | 57 | 7 | 448 |
| fixed-rate | 57 | 29 | 2298 |
| browser | 30 | 98 | 2820 |
| startup | 50 | 25 | 1315 |

Total: 528.3 min
