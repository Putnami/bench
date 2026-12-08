# Summary of 2026-12-07-web-reference

5 VMs, one A/A test each:

- r1 (browser, cache-behavior, fixed-rate, runtime, runtime-quota, startup, timing; rounds 1): A/A 10 valid passes of 10, gap between A and B 0.05% (at most 3%): passed, spread 5.91%
- r2 (browser, cache-behavior, fixed-rate, runtime, runtime-quota, startup, timing; rounds 2): A/A 10 valid passes of 10, gap between A and B 1.06% (at most 3%): passed, spread 4.76%
- r3 (browser, cache-behavior, fixed-rate, runtime, runtime-quota, startup, timing; rounds 3): A/A 10 valid passes of 10, gap between A and B 0.59% (at most 3%): passed, spread 5.72%
- r4 (runtime, runtime-quota, startup; rounds 4): A/A 10 valid passes of 10, gap between A and B 1.27% (at most 3%): passed, spread 5.97%
- r5 (runtime, runtime-quota, startup; rounds 5): A/A 10 valid passes of 10, gap between A and B 0.12% (at most 3%): passed, spread 4.84%

Parity: astro-default-cache ok, astro-default-render ok, next-cc-default-cache ok, next-cc-minimal-cache ok, next-default-cache ok, next-default-render ok, next-minimal-cache ok, next-minimal-render ok, next-pages-default-cache ok, next-pages-default-render ok, next-pages-minimal-cache ok, next-pages-minimal-render ok, putnami-web-bare-cache ok, putnami-web-bare-render ok, putnami-web-default-cache ok, putnami-web-default-render ok, putnami-web-minimal-cache ok, putnami-web-minimal-render ok, react-floor-default-cache ok, react-floor-default-render ok, react-floor-node-default-cache ok, react-floor-node-default-render ok, react-router-default-cache ok, react-router-default-render ok, react-router-minimal-cache ok, react-router-minimal-render ok, tanstack-start-default-cache ok, tanstack-start-default-render ok, vike-default-cache ok, vike-default-render ok, vike-minimal-cache ok, vike-minimal-render ok, waku-default-cache ok, waku-default-render ok

## parity probe (report only)

Pages of the parity check that send each header; compressed: the Content-Encoding a browser's Accept-Encoding gets; scripts encoded unasked: scripts sent compressed to a request with no Accept-Encoding.

| check | etag | x-powered-by | set-cookie | security headers | HEAD / | OPTIONS / | compressed | scripts encoded unasked | log lines per request |
|---|---|---|---|---|---|---|---|---|---|
| astro-default-cache | 2/8 | 0/8 | 0/8 | 0/8 | 200 | 200 | none | 0 | 0.0 |
| astro-default-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 200 | none | 0 | 0.0 |
| next-cc-default-cache | 3/8 | 8/8 | 0/8 | 0/8 | 200 | 405 | gzip | 0 | 0.0 |
| next-cc-minimal-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 405 | none | 0 | 0.0 |
| next-default-cache | 4/8 | 8/8 | 0/8 | 0/8 | 200 | 405 | gzip | 0 | 0.0 |
| next-default-render | 0/5 | 5/5 | 0/5 | 0/5 | 200 | 400 | gzip | 0 | 0.0 |
| next-minimal-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 405 | none | 0 | 0.0 |
| next-minimal-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 400 | none | 0 | 0.0 |
| next-pages-default-cache | 8/8 | 8/8 | 0/8 | 0/8 | 200 | 405 | gzip | 0 | 0.0 |
| next-pages-default-render | 5/5 | 5/5 | 0/5 | 0/5 | 200 | 400 | gzip | 0 | 0.0 |
| next-pages-minimal-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 405 | none | 0 | 0.0 |
| next-pages-minimal-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 400 | none | 0 | 0.0 |
| putnami-web-bare-cache | 4/8 | 0/8 | 0/8 | 0/8 | 404 | 404 | none | 0 | 0.0 |
| putnami-web-bare-render | 0/5 | 0/5 | 0/5 | 0/5 | 404 | 404 | none | 0 | 0.0 |
| putnami-web-default-cache | 4/8 | 0/8 | 8/8 | 8/8 | 200 | 204 | none | 0 | 0.0 |
| putnami-web-default-render | 0/5 | 0/5 | 5/5 | 5/5 | 200 | 204 | none | 0 | 0.0 |
| putnami-web-minimal-cache | 4/8 | 0/8 | 0/8 | 0/8 | 200 | 204 | none | 0 | 0.0 |
| putnami-web-minimal-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 204 | none | 0 | 0.0 |
| react-floor-default-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 405 | none | 0 | 0.0 |
| react-floor-default-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 200 | none | 0 | 0.0 |
| react-floor-node-default-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 405 | none | 0 | 0.0 |
| react-floor-node-default-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 200 | none | 0 | 0.0 |
| react-router-default-cache | 1/8 | 0/8 | 0/8 | 0/8 | 200 | 405 | br | 0 | 0.37 |
| react-router-default-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 405 | br | 0 | 0.54 |
| react-router-minimal-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 405 | none | 0 | 0.09 |
| react-router-minimal-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 405 | none | 0 | 0.15 |
| tanstack-start-default-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 200 | none | 0 | 0.0 |
| tanstack-start-default-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 200 | none | 0 | 0.0 |
| vike-default-cache | 2/8 | 0/8 | 0/8 | 0/8 | 200 | 200 | br | 0 | 0.0 |
| vike-default-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 200 | none | 0 | 0.0 |
| vike-minimal-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 200 | none | 0 | 0.0 |
| vike-minimal-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 200 | none | 0 | 0.0 |
| waku-default-cache | 0/8 | 0/8 | 0/8 | 0/8 | 200 | 200 | none | 0 | 0.0 |
| waku-default-render | 0/5 | 0/5 | 0/5 | 0/5 | 200 | 200 | none | 0 | 0.0 |

## part A, runtime: cpu_per_request, median (min-max)

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro | default | 127 (126-136) | 272 (256-283) | 800 (763-888) | 2636 (2617-2831) | 511 (494-665) | 359 (337-419) |
| next | minimal | 431 (419-456) | 1752 (1688-1875) | 4624 (4296-4755) | 29079 (25779-29769) | 2306 (2155-2369) | 2151 (2101-2367) |
| next-cc | minimal | - | - | - | - | - | - |
| next-pages | minimal | 201 (192-204) | 682 (663-719) | 1223 (1166-1261) | 4528 (4464-4589) | 730 (709-746) | 586 (582-635) |
| putnami-web | minimal | 10 (9-10) | 71 (68-73) | 337 (328-359) | 2057 (1991-2114) | 112 (111-114) | 190 (176-206) |
| react-floor | default | 7 (7-8) | 28 (28-29) | 224 (223-225) | 1958 (1942-1981) | 46 (46-48) | 88 (88-93) |
| react-floor-node | default | 13 (12-13) | 44 (43-47) | 278 (251-289) | 2363 (2206-2482) | 60 (59-62) | 110 (102-139) |
| react-router | minimal | 108 (103-110) | 650 (609-668) | 1367 (1309-1448) | 6412 (6061-6481) | 749 (713-769) | 854 (813-870) |
| tanstack-start | default | 38 (36-40) | 401 (392-477) | 809 (769-1000) | 3523 (3446-5174) | 500 (479-611) | 527 (511-694) |
| vike | minimal | 107 (106-113) | 753 (738-794) | 1318 (1274-1392) | 5244 (5125-5312) | 806 (777-824) | - |
| waku | default | 80 (77-85) | 817 (773-933) | 2737 (2580-3027) | 22771 (21981-24362) | 986 (912-1093) | 1419 (1370-1524) |

## part A, runtime: peak_rps, median (min-max)

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro | default | 7858 (7332-7955) | 3677 (3526-3903) | 1250 (1127-1310) | 380 (354-382) | 1956 (1503-2023) | 2184 (1975-2256) |
| next | minimal | 2322 (2191-2388) | 571 (534-593) | 216 (210-233) | 35 (34-39) | 434 (422-464) | 465 (422-476) |
| next-cc | minimal | - | - | - | - | - | - |
| next-pages | minimal | 4981 (4907-5220) | 1468 (1391-1508) | 818 (794-858) | 221 (218-225) | 1370 (1340-1410) | 1691 (1564-1712) |
| putnami-web | minimal | 102121 (100602-105775) | 14073 (13763-14650) | 2968 (2788-3049) | 485 (472-502) | 8904 (8751-8987) | 2842 (2810-2883) |
| react-floor | default | 133603 (129477-135698) | 35382 (34636-36174) | 4456 (4436-4489) | 511 (505-514) | 21511 (20977-21952) | 2945 (2939-2948) |
| react-floor-node | default | 77979 (76752-81180) | 22520 (21176-23187) | 3592 (3459-3992) | 424 (403-454) | 16577 (16154-16970) | 3071 (2956-3079) |
| react-router | minimal | 9280 (9067-9682) | 1540 (1499-1641) | 732 (691-764) | 156 (155-165) | 1334 (1302-1403) | 1171 (1150-1229) |
| tanstack-start | default | 26611 (25183-27562) | 2497 (2097-2555) | 1237 (1001-1301) | 284 (194-291) | 2001 (1637-2087) | 1898 (1442-1956) |
| vike | minimal | 9374 (8883-9458) | 1328 (1260-1355) | 758 (718-785) | 191 (188-195) | 1241 (1214-1287) | - |
| waku | default | 12471 (11791-13010) | 1225 (1073-1293) | 366 (331-388) | 44 (41-46) | 1013 (915-1097) | 705 (656-730) |

## part A, runtime: memory_under_load, median (min-max)

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro | default | 78 (77-79) | 90 (86-98) | 130 (125-133) | 150 (148-153) | 155 (152-158) | 151 (147-153) |
| next | minimal | 110 (107-111) | 127 (125-128) | 141 (135-148) | 200 (193-211) | 166 (159-170) | 164 (157-166) |
| next-cc | minimal | - | - | - | - | - | - |
| next-pages | minimal | 93 (93-94) | 127 (116-132) | 132 (124-137) | 128 (117-131) | 133 (130-138) | 128 (126-138) |
| putnami-web | minimal | 21 (20-21) | 42 (42-43) | 55 (55-56) | 90 (89-93) | 54 (54-56) | 56 (55-58) |
| react-floor | default | 19 (19-19) | 31 (29-32) | 39 (39-40) | 66 (65-68) | 34 (33-38) | 46 (45-46) |
| react-floor-node | default | 37 (36-37) | 64 (63-64) | 99 (97-104) | 107 (102-120) | 104 (98-115) | 107 (102-118) |
| react-router | minimal | 83 (82-85) | 106 (104-108) | 128 (127-131) | 139 (130-141) | 140 (131-144) | 141 (132-144) |
| tanstack-start | default | 74 (74-75) | 100 (94-101) | 112 (109-117) | 111 (108-125) | 113 (111-127) | 115 (112-128) |
| vike | minimal | 70 (69-71) | 102 (100-104) | 110 (106-121) | 132 (122-141) | 129 (122-138) | - |
| waku | default | 75 (75-76) | 97 (93-106) | 105 (97-108) | 173 (157-181) | 127 (108-127) | 127 (108-128) |

## part A, runtime-quota: cpu_per_request, median (min-max)

| subject | profile | / | /table/1000 |
|---|---|---|---|
| putnami-web | minimal | 70 (69-73) | 2123 (2066-2204) |
| react-floor | default | 29 (28-30) | 1985 (1962-2035) |

## part A, runtime-quota: peak_rps, median (min-max)

| subject | profile | / | /table/1000 |
|---|---|---|---|
| putnami-web | minimal | 14276 (13650-14561) | 471 (454-484) |
| react-floor | default | 34510 (33683-35156) | 504 (492-510) |

## part A, runtime-quota: memory_under_load, median (min-max)

| subject | profile | / | /table/1000 |
|---|---|---|---|
| putnami-web | minimal | 46 (45-48) | 100 (97-103) |
| react-floor | default | 30 (30-31) | 71 (69-74) |

## part A, fixed-rate: latency_p50 ms

| subject | profile | / | /table/1000 |
|---|---|---|---|
| astro | default | 0.34 (0.34-0.35) | 2.73 (2.46-2.75) |
| next | minimal | 1.57 (1.50-1.57) | 26.02 (22.36-26.41) |
| next-cc | minimal | - | - |
| next-pages | minimal | 0.58 (0.54-0.58) | 4.27 (3.91-4.28) |
| putnami-web | minimal | 0.11 (0.09-0.11) | 2.34 (2.09-2.36) |
| react-floor | default | 0.06 (0.05-0.06) | 2.18 (2.04-2.19) |
| react-floor-node | default | 0.07 (0.06-0.07) | 2.46 (2.29-2.47) |
| react-router | minimal | 0.66 (0.63-0.66) | 5.71 (5.27-5.86) |
| tanstack-start | default | 0.38 (0.36-0.39) | 3.46 (3.24-3.49) |
| vike | minimal | 0.81 (0.79-0.82) | 5.30 (4.87-5.42) |
| waku | default | 1.94 (1.92-1.96) | 20.77 (19.37-21.38) |

## part A, fixed-rate: latency_p99 ms

| subject | profile | / | /table/1000 |
|---|---|---|---|
| astro | default | 3.51 (2.13-3.52) | 8.60 (8.26-8.90) |
| next | minimal | 55.76 (49.10-59.62) | 48.10 (47.53-51.74) |
| next-cc | minimal | - | - |
| next-pages | minimal | 14.38 (10.06-15.19) | 9.38 (8.89-10.52) |
| putnami-web | minimal | 0.39 (0.30-0.39) | 3.96 (2.90-4.43) |
| react-floor | default | 0.13 (0.11-0.13) | 2.99 (2.90-3.00) |
| react-floor-node | default | 0.12 (0.11-0.12) | 5.91 (5.89-5.93) |
| react-router | minimal | 9.39 (8.56-13.54) | 13.85 (12.14-15.56) |
| tanstack-start | default | 4.78 (4.49-5.13) | 7.43 (7.35-11.25) |
| vike | minimal | 13.63 (13.43-16.00) | 16.21 (14.56-16.25) |
| waku | default | 5.16 (5.11-5.78) | 32.30 (32.22-33.70) |

## part A, timing: ttfb ms

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro | default | 0.67 (0.67-0.67) | 1.12 (1.07-1.14) | 1.41 (1.39-1.57) | 2.83 (2.76-2.88) | 1.17 (1.05-1.17) | 0.62 (0.61-0.63) |
| next | minimal | 1.19 (1.18-1.21) | 4.01 (3.88-4.33) | 5.87 (5.55-6.02) | 30.52 (27.45-30.65) | 2.72 (2.57-2.91) | 2.41 (2.39-2.45) |
| next-cc | minimal | - | - | - | - | - | - |
| next-pages | minimal | 0.94 (0.93-0.98) | 1.48 (1.45-1.49) | 1.98 (1.98-1.99) | 4.34 (4.30-4.40) | 0.96 (0.94-0.96) | 21.28 (21.24-21.28) |
| putnami-web | minimal | 0.06 (0.05-0.06) | 0.50 (0.49-0.56) | 1.10 (1.00-1.11) | 1.56 (1.48-1.63) | 0.33 (0.31-0.35) | 0.38 (0.35-0.41) |
| react-floor | default | 0.03 (0.03-0.03) | 0.15 (0.15-0.16) | 0.40 (0.38-0.40) | 1.77 (1.76-1.78) | 0.10 (0.10-0.10) | 0.18 (0.18-0.19) |
| react-floor-node | default | 0.10 (0.10-0.11) | 0.34 (0.33-0.36) | 0.66 (0.64-0.71) | 2.30 (2.23-2.31) | 0.20 (0.20-0.20) | 0.28 (0.27-0.28) |
| react-router | minimal | 0.68 (0.66-0.68) | 1.90 (1.88-1.91) | 3.06 (2.97-3.28) | 5.50 (5.26-5.51) | 1.20 (1.18-1.23) | 1.05 (1.04-1.05) |
| tanstack-start | default | 0.43 (0.43-0.44) | 1.50 (1.48-1.51) | 1.98 (1.96-2.13) | 4.16 (4.02-4.17) | 0.83 (0.82-0.84) | 0.88 (0.85-0.90) |
| vike | minimal | 0.51 (0.49-0.51) | 1.93 (1.86-2.05) | 2.33 (2.23-2.39) | 5.64 (5.59-5.77) | 1.30 (1.29-1.31) | 1.69 (1.63-1.72) |
| waku | default | 0.47 (0.47-0.50) | 1.91 (1.86-1.94) | 3.12 (3.12-3.14) | 16.61 (16.07-17.41) | 1.24 (1.23-1.26) | 1.06 (1.03-1.10) |

## part A, timing: first_content ms

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro | default | 0.67 (0.67-0.67) | 1.12 (1.07-1.14) | 1.41 (1.39-1.57) | 2.83 (2.76-2.88) | 1.17 (1.05-1.17) | 0.62 (0.61-0.63) |
| next | minimal | 1.34 (1.31-1.36) | 4.08 (3.98-4.41) | 6.01 (5.70-6.32) | 30.61 (27.48-30.67) | 2.78 (2.63-2.97) | 2.45 (2.44-2.50) |
| next-cc | minimal | - | - | - | - | - | - |
| next-pages | minimal | 0.94 (0.93-0.98) | 1.48 (1.45-1.49) | 1.98 (1.98-1.99) | 4.34 (4.30-4.40) | 0.96 (0.94-0.96) | 21.28 (21.24-21.28) |
| putnami-web | minimal | 0.06 (0.05-0.06) | 0.50 (0.49-0.56) | 1.10 (1.00-1.11) | 2.17 (2.16-2.38) | 0.33 (0.31-0.35) | 0.38 (0.35-0.41) |
| react-floor | default | 0.03 (0.03-0.03) | 0.15 (0.15-0.16) | 0.40 (0.38-0.40) | 1.77 (1.76-1.78) | 0.10 (0.10-0.10) | 0.18 (0.18-0.19) |
| react-floor-node | default | 0.10 (0.10-0.11) | 0.34 (0.33-0.36) | 0.66 (0.64-0.71) | 2.30 (2.23-2.31) | 0.20 (0.20-0.20) | 0.28 (0.27-0.28) |
| react-router | minimal | 0.68 (0.66-0.68) | 1.90 (1.88-1.91) | 3.06 (2.97-3.28) | 5.50 (5.26-5.51) | 1.20 (1.18-1.23) | 1.05 (1.04-1.05) |
| tanstack-start | default | 0.43 (0.43-0.44) | 1.50 (1.48-1.51) | 1.98 (1.96-2.13) | 4.16 (4.02-4.17) | 0.83 (0.82-0.84) | 0.88 (0.85-0.90) |
| vike | minimal | 0.51 (0.49-0.51) | 1.93 (1.86-2.05) | 2.33 (2.23-2.39) | 5.64 (5.59-5.77) | 1.30 (1.29-1.31) | 1.69 (1.63-1.72) |
| waku | default | 0.47 (0.47-0.50) | 3.45 (3.45-3.49) | 4.65 (4.55-4.68) | 19.71 (19.17-20.44) | 2.51 (2.51-2.60) | 2.27 (2.24-2.31) |

## part A, timing: last_byte ms

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro | default | 0.83 (0.82-0.83) | 1.22 (1.20-1.22) | 1.57 (1.55-1.71) | 3.27 (2.93-3.34) | 1.26 (1.14-1.30) | 21.19 (21.16-21.23) |
| next | minimal | 1.53 (1.52-1.54) | 4.29 (4.09-4.54) | 6.09 (5.80-6.42) | 31.11 (29.36-31.63) | 2.94 (2.75-3.05) | 22.01 (21.90-22.28) |
| next-cc | minimal | - | - | - | - | - | - |
| next-pages | minimal | 1.03 (0.99-1.05) | 1.63 (1.60-1.68) | 2.07 (2.07-2.08) | 4.50 (4.46-4.57) | 1.03 (1.01-1.04) | 21.36 (21.33-21.43) |
| putnami-web | minimal | 0.07 (0.06-0.07) | 0.54 (0.50-0.58) | 1.12 (1.03-1.14) | 2.33 (2.27-2.48) | 0.34 (0.32-0.37) | 21.55 (21.54-21.68) |
| react-floor | default | 0.04 (0.04-0.04) | 0.16 (0.16-0.17) | 0.42 (0.40-0.43) | 1.93 (1.91-1.93) | 0.11 (0.11-0.11) | 21.34 (21.34-21.35) |
| react-floor-node | default | 0.16 (0.16-0.16) | 0.40 (0.40-0.42) | 0.73 (0.71-0.78) | 2.45 (2.45-2.46) | 0.24 (0.23-0.24) | 20.67 (20.64-20.69) |
| react-router | minimal | 0.79 (0.77-0.80) | 2.04 (2.01-2.08) | 3.48 (3.20-3.62) | 6.19 (6.07-6.22) | 1.28 (1.26-1.31) | 21.00 (20.91-21.07) |
| tanstack-start | default | 0.52 (0.51-0.53) | 1.56 (1.55-1.57) | 2.05 (2.02-2.21) | 4.46 (4.43-4.47) | 0.88 (0.88-0.90) | 20.96 (20.85-21.31) |
| vike | minimal | 0.58 (0.56-0.58) | 2.04 (2.01-2.13) | 2.49 (2.39-2.59) | 5.95 (5.89-5.96) | 1.36 (1.36-1.38) | 21.99 (21.97-22.04) |
| waku | default | 0.58 (0.58-0.61) | 3.54 (3.51-3.55) | 4.76 (4.64-4.78) | 20.12 (19.57-20.88) | 2.57 (2.56-2.66) | 23.44 (23.41-23.47) |

## part B, runtime: cpu_per_request, median (min-max)

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro | default | 77 (76-80) | 138 (136-149) | 343 (335-382) | 324 (317-346) | 750 (737-1149) | 730 (710-1106) |
| next | minimal | 217 (208-219) | 815 (801-855) | 835 (798-856) | 807 (789-834) | 5522 (5194-5863) | 4988 (4824-5485) |
| next-cc | minimal | 225 (212-231) | 835 (805-861) | 36326 (32826-39413) | 857 (805-873) | 7806 (7111-8548) | 6186 (5455-6776) |
| next-pages | minimal | 131 (126-134) | 399 (391-402) | 399 (392-409) | 397 (385-404) | 1138 (1093-1195) | 1084 (1050-1153) |
| putnami-web | minimal | 18 (18-19) | 30 (30-31) | 47 (46-47) | 29 (29-30) | 24 (23-25) | 364 (340-405) |
| react-floor | default | 9 (8-9) | 20 (19-20) | 20 (20-21) | 20 (20-20) | 13 (12-14) | 210 (209-214) |
| react-floor-node | default | 14 (13-14) | 80 (77-83) | 80 (78-83) | 79 (78-85) | 20 (19-21) | 345 (316-353) |
| react-router | minimal | 83 (81-87) | 5617 (5375-5732) | 6508 (6111-6529) | 6478 (6154-6653) | 1429 (1324-1474) | 1376 (1269-1420) |
| tanstack-start | default | 397 (386-412) | 3817 (3806-4036) | 3923 (3906-4162) | 3790 (3775-4033) | 802 (789-846) | 778 (774-822) |
| vike | minimal | 222 (215-229) | 391 (371-401) | 7224 (7220-7647) | 7186 (7006-7474) | 1728 (1690-1829) | 1620 (1595-1708) |
| waku | default | 152 (148-158) | 625 (554-637) | 27197 (27082-29011) | 25595 (24899-27294) | 3557 (3487-3867) | 3251 (3204-3531) |

## part B, runtime: peak_rps, median (min-max)

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro | default | 12908 (12557-13150) | 7250 (6731-7365) | 2918 (2618-2984) | 3087 (2890-3153) | 1198 (842-1207) | 1215 (867-1240) |
| next | minimal | 4608 (4575-4799) | 1228 (1170-1250) | 1198 (1169-1255) | 1240 (1197-1268) | 181 (171-193) | 201 (182-207) |
| next-cc | minimal | 4455 (4339-4714) | 1198 (1163-1243) | 28 (26-31) | 1167 (1146-1243) | 128 (117-141) | 162 (148-183) |
| next-pages | minimal | 7631 (7441-7916) | 2508 (2488-2560) | 2505 (2444-2549) | 2522 (2476-2599) | 879 (837-915) | 922 (867-952) |
| putnami-web | minimal | 55398 (53221-56400) | 32894 (32166-33362) | 21232 (21033-21594) | 34127 (33478-34971) | 41730 (40075-42862) | 2319 (2167-2488) |
| react-floor | default | 116205 (109618-118334) | 50663 (48871-51583) | 49088 (47933-50384) | 50108 (49755-50353) | 77961 (72863-81418) | 2874 (2848-2888) |
| react-floor-node | default | 72209 (69518-75403) | 12523 (12044-12919) | 12546 (12072-12776) | 12600 (11807-12833) | 48900 (48056-51537) | 2058 (2028-2177) |
| react-router | minimal | 12006 (11468-12311) | 177 (174-186) | 154 (153-162) | 152 (150-161) | 674 (653-716) | 693 (678-742) |
| tanstack-start | default | 2521 (2424-2593) | 262 (248-263) | 255 (240-256) | 264 (248-265) | 1239 (1179-1258) | 1276 (1215-1282) |
| vike | minimal | 4496 (4373-4642) | 2555 (2495-2693) | 139 (131-139) | 139 (134-143) | 579 (547-592) | 617 (585-627) |
| waku | default | 6590 (6311-6736) | 1601 (1571-1805) | 37 (35-37) | 39 (37-40) | 281 (259-287) | 308 (283-312) |

## part B, runtime: memory_under_load, median (min-max)

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro | default | 60 (60-61) | 107 (107-109) | 174 (171-192) | 179 (171-191) | 130 (122-133) | 129 (124-132) |
| next | minimal | 101 (100-101) | 120 (117-124) | 130 (120-135) | 131 (125-138) | 164 (161-168) | 167 (163-173) |
| next-cc | minimal | 102 (101-102) | 122 (120-131) | 245 (235-279) | 211 (201-236) | 217 (212-245) | 223 (218-252) |
| next-pages | minimal | 88 (87-90) | 110 (108-115) | 116 (110-119) | 116 (114-118) | 136 (134-140) | 139 (135-141) |
| putnami-web | minimal | 24 (24-27) | 21 (19-22) | 41 (40-42) | 26 (24-27) | 82 (82-83) | 124 (123-125) |
| react-floor | default | 22 (21-22) | 16 (14-16) | 28 (27-29) | 18 (18-19) | 33 (32-33) | 53 (52-55) |
| react-floor-node | default | 39 (39-39) | 59 (58-60) | 62 (61-63) | 61 (60-63) | 71 (69-71) | 93 (91-97) |
| react-router | minimal | 63 (61-64) | 105 (102-120) | 125 (105-133) | 131 (120-133) | 127 (120-131) | 127 (118-130) |
| tanstack-start | default | 99 (98-99) | 107 (97-114) | 118 (100-120) | 117 (99-127) | 119 (118-126) | 118 (117-126) |
| vike | minimal | 78 (77-82) | 112 (111-112) | 135 (120-139) | 131 (129-136) | 136 (132-159) | 134 (131-157) |
| waku | default | 80 (80-81) | 150 (149-153) | 205 (204-212) | 209 (206-220) | 176 (172-185) | 178 (175-187) |

## part B, fixed-rate: latency_p50 ms

| subject | profile | /static |
|---|---|---|
| astro | default | 0.53 (0.51-0.54) |
| next | minimal | 1.19 (1.16-1.19) |
| next-cc | minimal | 1.19 (1.16-1.22) |
| next-pages | minimal | 0.83 (0.79-0.84) |
| putnami-web | minimal | 0.32 (0.31-0.32) |
| react-floor | default | 0.27 (0.26-0.27) |
| react-floor-node | default | 0.36 (0.36-0.37) |
| react-router | minimal | 28.55 (27.89-28.68) |
| tanstack-start | default | 24.67 (24.45-24.77) |
| vike | minimal | 0.79 (0.76-0.80) |
| waku | default | 0.95 (0.92-0.96) |

## part B, fixed-rate: latency_p99 ms

| subject | profile | /static |
|---|---|---|
| astro | default | 1.43 (1.16-2.04) |
| next | minimal | 4.40 (3.52-4.41) |
| next-cc | minimal | 4.42 (3.84-4.42) |
| next-pages | minimal | 3.85 (2.83-4.00) |
| putnami-web | minimal | 0.54 (0.53-0.57) |
| react-floor | default | 0.49 (0.49-0.51) |
| react-floor-node | default | 0.60 (0.60-0.67) |
| react-router | minimal | 58.54 (51.57-59.74) |
| tanstack-start | default | 39.34 (36.75-40.68) |
| vike | minimal | 13.20 (11.70-15.96) |
| waku | default | 15.34 (12.15-15.45) |

## part B, timing: ttfb ms

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro | default | 0.36 (0.36-0.37) | 0.38 (0.38-0.38) | 0.68 (0.68-0.70) | 0.66 (0.64-0.67) | 22.25 (22.10-22.26) | 21.87 (21.86-21.89) |
| next | minimal | 0.93 (0.88-0.97) | 1.24 (1.21-1.25) | 1.18 (1.15-1.18) | 1.16 (1.15-1.17) | 6.75 (6.14-7.04) | 24.80 (24.49-25.33) |
| next-cc | minimal | 0.88 (0.86-0.90) | 1.19 (1.19-1.21) | 1.59 (1.51-1.62) | 1.15 (1.14-1.16) | 1.34 (1.29-1.39) | 1.02 (1.01-1.03) |
| next-pages | minimal | 0.56 (0.56-0.57) | 0.88 (0.88-0.89) | 0.82 (0.81-0.82) | 0.76 (0.76-0.77) | 22.16 (22.15-22.17) | 22.16 (21.96-22.18) |
| putnami-web | minimal | 0.08 (0.07-0.08) | 0.09 (0.09-0.09) | 0.09 (0.09-0.09) | 0.09 (0.09-0.09) | 0.09 (0.09-0.09) | 21.30 (21.18-21.32) |
| react-floor | default | 0.03 (0.03-0.03) | 0.07 (0.07-0.07) | 0.07 (0.07-0.07) | 0.08 (0.07-0.08) | 0.04 (0.04-0.04) | 20.65 (20.58-20.70) |
| react-floor-node | default | 0.09 (0.08-0.10) | 0.17 (0.17-0.17) | 0.15 (0.15-0.16) | 0.14 (0.14-0.15) | 0.10 (0.10-0.11) | 20.79 (20.69-20.79) |
| react-router | minimal | 0.38 (0.37-0.38) | 26.88 (26.30-26.93) | 26.61 (26.34-26.64) | 26.26 (25.74-26.31) | 22.02 (22.01-22.10) | 21.90 (21.84-21.91) |
| tanstack-start | default | 1.50 (1.49-1.53) | 24.64 (24.30-24.86) | 24.36 (24.11-24.58) | 24.09 (24.04-24.16) | 21.62 (21.55-21.63) | 21.40 (21.39-21.42) |
| vike | minimal | 0.56 (0.55-0.57) | 0.66 (0.65-0.66) | 27.03 (26.53-27.27) | 26.49 (26.13-26.77) | 22.34 (22.19-22.35) | 22.09 (21.99-22.13) |
| waku | default | 0.35 (0.35-0.36) | 0.35 (0.35-0.35) | 17.56 (17.15-18.30) | 17.88 (16.99-19.40) | 2.74 (2.66-2.84) | 24.76 (24.72-24.92) |

## part B, timing: first_content ms

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro | default | 0.36 (0.36-0.37) | 0.38 (0.38-0.38) | 0.68 (0.68-0.70) | 0.66 (0.64-0.67) | 22.25 (22.10-22.26) | 21.87 (21.86-21.89) |
| next | minimal | 0.93 (0.88-0.97) | 1.24 (1.21-1.25) | 1.18 (1.15-1.18) | 1.16 (1.15-1.17) | 6.86 (6.24-7.16) | 24.80 (24.59-25.33) |
| next-cc | minimal | 0.88 (0.86-0.90) | 1.19 (1.19-1.21) | 38.39 (37.55-39.47) | 1.15 (1.14-1.16) | 8.79 (8.31-8.81) | 25.96 (25.71-26.09) |
| next-pages | minimal | 0.56 (0.56-0.57) | 0.88 (0.88-0.89) | 0.82 (0.81-0.82) | 0.76 (0.76-0.77) | 22.16 (22.15-22.17) | 22.16 (21.96-22.18) |
| putnami-web | minimal | 0.08 (0.07-0.08) | 0.09 (0.09-0.09) | 0.09 (0.09-0.09) | 0.09 (0.09-0.09) | 0.09 (0.09-0.09) | 21.33 (21.22-21.37) |
| react-floor | default | 0.03 (0.03-0.03) | 0.07 (0.07-0.07) | 0.07 (0.07-0.07) | 0.08 (0.07-0.08) | 0.04 (0.04-0.04) | 20.65 (20.58-20.70) |
| react-floor-node | default | 0.09 (0.08-0.10) | 0.17 (0.17-0.17) | 0.15 (0.15-0.16) | 0.14 (0.14-0.15) | 0.10 (0.10-0.11) | 20.79 (20.69-20.79) |
| react-router | minimal | 0.38 (0.37-0.38) | 26.88 (26.30-26.93) | 26.61 (26.34-26.64) | 26.26 (25.74-26.31) | 22.02 (22.01-22.10) | 21.90 (21.84-21.91) |
| tanstack-start | default | 1.50 (1.49-1.53) | 24.64 (24.30-24.86) | 24.36 (24.11-24.58) | 24.09 (24.04-24.16) | 21.62 (21.55-21.63) | 21.40 (21.39-21.42) |
| vike | minimal | 0.56 (0.55-0.57) | 0.66 (0.65-0.66) | 27.03 (26.53-27.27) | 26.49 (26.13-26.77) | 22.34 (22.19-22.35) | 22.09 (21.99-22.13) |
| waku | default | 0.51 (0.51-0.51) | 0.59 (0.58-0.60) | 21.45 (20.31-21.95) | 20.68 (20.39-22.35) | 4.28 (4.19-4.33) | 26.04 (26.00-26.08) |

## part B, timing: last_byte ms

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro | default | 0.47 (0.47-0.49) | 0.49 (0.48-0.49) | 0.78 (0.78-0.80) | 0.76 (0.73-0.77) | 22.29 (22.14-22.35) | 22.05 (22.01-22.07) |
| next | minimal | 1.00 (0.97-1.07) | 1.66 (1.63-1.68) | 1.60 (1.57-1.61) | 1.58 (1.57-1.58) | 7.10 (6.32-7.22) | 24.92 (24.67-25.46) |
| next-cc | minimal | 0.96 (0.94-0.98) | 1.61 (1.61-1.62) | 38.64 (37.93-39.80) | 1.55 (1.55-1.57) | 9.08 (8.96-9.17) | 26.14 (25.84-26.24) |
| next-pages | minimal | 0.62 (0.62-0.63) | 1.04 (1.03-1.04) | 0.97 (0.96-0.98) | 0.92 (0.92-0.93) | 22.22 (22.19-22.24) | 22.21 (22.05-22.22) |
| putnami-web | minimal | 0.09 (0.08-0.09) | 0.14 (0.13-0.14) | 0.14 (0.14-0.14) | 0.13 (0.12-0.13) | 0.10 (0.10-0.11) | 21.34 (21.23-21.39) |
| react-floor | default | 0.04 (0.04-0.04) | 0.10 (0.10-0.11) | 0.10 (0.10-0.10) | 0.11 (0.11-0.11) | 0.05 (0.05-0.05) | 20.67 (20.60-20.72) |
| react-floor-node | default | 0.11 (0.11-0.13) | 0.24 (0.24-0.24) | 0.23 (0.23-0.24) | 0.22 (0.22-0.23) | 0.12 (0.12-0.14) | 20.87 (20.76-20.88) |
| react-router | minimal | 0.47 (0.47-0.48) | 27.19 (26.56-27.21) | 26.84 (26.56-26.89) | 26.50 (25.97-26.54) | 22.14 (22.08-22.22) | 21.94 (21.88-21.96) |
| tanstack-start | default | 1.59 (1.56-1.60) | 24.82 (24.58-25.02) | 24.68 (24.32-24.78) | 24.25 (24.20-24.44) | 21.66 (21.59-21.67) | 21.46 (21.42-21.46) |
| vike | minimal | 0.69 (0.68-0.70) | 0.87 (0.87-0.88) | 27.17 (26.68-27.41) | 26.63 (26.26-26.91) | 22.40 (22.25-22.49) | 22.18 (22.06-22.20) |
| waku | default | 0.61 (0.60-0.62) | 1.18 (1.12-1.22) | 21.94 (20.72-22.36) | 21.09 (20.82-22.75) | 4.35 (4.27-4.38) | 26.12 (26.04-26.20) |

## part A, from React to the defaults: runtime cpu_per_request µs, median (min-max)

| subject | step | / | /table/1000 |
|---|---|---|---|
| next | react-floor-node default | 44 (43-47) | 2363 (2206-2482) |
| next | next minimal | 1752 (1688-1875) | 29079 (25779-29769) |
| next | next default | 1893 (1776-1930) | 28041 (27545-29319) |
| next-pages | react-floor-node default | 44 (43-47) | 2363 (2206-2482) |
| next-pages | next-pages minimal | 682 (663-719) | 4528 (4464-4589) |
| next-pages | next-pages default | 773 (730-776) | 5010 (4847-5119) |
| putnami-web | react-floor default | 28 (28-29) | 1958 (1942-1981) |
| putnami-web | putnami-web bare | 68 (67-71) | 2092 (2019-2130) |
| putnami-web | putnami-web minimal | 71 (68-73) | 2057 (1991-2114) |
| putnami-web | putnami-web default | 90 (88-92) | 2171 (2111-2252) |
| react-router | react-floor-node default | 44 (43-47) | 2363 (2206-2482) |
| react-router | react-router minimal | 650 (609-668) | 6412 (6061-6481) |
| react-router | react-router default | 769 (714-782) | 6649 (6390-6820) |
| vike | react-floor-node default | 44 (43-47) | 2363 (2206-2482) |
| vike | vike minimal | 753 (738-794) | 5244 (5125-5312) |
| vike | vike default | 775 (766-812) | 5536 (5527-5781) |

## part A, price of the defaults: runtime cpu_per_request µs, difference of the medians

| subject | profiles | / | /table/1000 |
|---|---|---|---|
| next | default − minimal | +141 | -1038 |
| next-pages | default − minimal | +91 | +482 |
| putnami-web | default − minimal | +19 | +114 |
| putnami-web | minimal − bare | +3 | -35 |
| react-router | default − minimal | +120 | +237 |
| vike | default − minimal | +21 | +293 |

## part B, from React to the defaults: runtime cpu_per_request µs, median (min-max)

| subject | step | /static | /user/live |
|---|---|---|---|
| next | react-floor-node default | 80 (77-83) | 345 (316-353) |
| next | next minimal | 815 (801-855) | 4988 (4824-5485) |
| next | next default | 1530 (1473-1581) | 5081 (4853-5393) |
| next-cc | react-floor-node default | 80 (77-83) | 345 (316-353) |
| next-cc | next-cc minimal | 835 (805-861) | 6186 (5455-6776) |
| next-cc | next-cc default | 1552 (1476-1568) | 6132 (5705-6405) |
| next-pages | react-floor-node default | 80 (77-83) | 345 (316-353) |
| next-pages | next-pages minimal | 399 (391-402) | 1084 (1050-1153) |
| next-pages | next-pages default | 714 (695-737) | 1288 (1186-1551) |
| putnami-web | react-floor default | 20 (19-20) | 210 (209-214) |
| putnami-web | putnami-web bare | 30 (30-32) | 378 (366-403) |
| putnami-web | putnami-web minimal | 30 (30-31) | 364 (340-405) |
| putnami-web | putnami-web default | 37 (37-38) | 414 (400-442) |
| react-router | react-floor-node default | 80 (77-83) | 345 (316-353) |
| react-router | react-router minimal | 5617 (5375-5732) | 1376 (1269-1420) |
| react-router | react-router default | 5718 (5538-5811) | 1519 (1438-1608) |
| vike | react-floor-node default | 80 (77-83) | 345 (316-353) |
| vike | vike minimal | 391 (371-401) | 1620 (1595-1708) |
| vike | vike default | 433 (393-439) | 1786 (1719-1878) |

## part B, price of the defaults: runtime cpu_per_request µs, difference of the medians

| subject | profiles | /static | /user/live |
|---|---|---|---|
| next | default − minimal | +715 | +93 |
| next-cc | default − minimal | +717 | -53 |
| next-pages | default − minimal | +315 | +204 |
| putnami-web | default − minimal | +7 | +51 |
| putnami-web | minimal − bare | +1 | -14 |
| react-router | default − minimal | +101 | +144 |
| vike | default − minimal | +42 | +166 |

## browser, median of the rounds

Compare the pages of one class at a time (web/SPEC.md, "Page classes").

| class | page | subject | profile | lcp ms | tbt ms | html KiB gzip | js KiB gzip | hydrated |
|---|---|---|---|---|---|---|---|---|
| per request | render:/ | astro | default | 44 (44-44) | 0 (0-0) | 0.4 (0.4-0.4) | 0.0 (0.0-0.0) | - |
| per request | render:/ | next | minimal | 64 (60-68) | 71 (71-73) | 1.5 (1.5-1.5) | 133.5 (133.5-133.5) | - |
| per request | render:/ | next-pages | minimal | 52 (52-56) | 0 (0-43) | 0.8 (0.8-0.8) | 116.0 (116.0-116.0) | - |
| per request | render:/ | putnami-web | minimal | 44 (44-48) | 0 (0-0) | 0.5 (0.5-0.5) | 108.3 (108.3-108.3) | - |
| per request | render:/ | react-floor | default | 48 (44-48) | 0 (0-0) | 0.4 (0.4-0.4) | 65.2 (65.2-65.2) | - |
| per request | render:/ | react-floor-node | default | 44 (40-44) | 0 (0-0) | 0.4 (0.4-0.4) | 65.2 (65.2-65.2) | - |
| per request | render:/ | react-router | minimal | 68 (64-68) | 9 (8-9) | 1.9 (1.9-1.9) | 112.5 (112.5-112.5) | - |
| per request | render:/ | tanstack-start | default | 52 (52-52) | 0 (0-0) | 0.9 (0.9-0.9) | 107.3 (107.3-107.3) | - |
| per request | render:/ | vike | minimal | 56 (52-56) | 16 (16-16) | 0.6 (0.6-0.6) | 95.5 (95.5-95.5) | - |
| per request | render:/ | waku | default | 56 (52-60) | 0 (0-0) | 1.7 (1.7-1.7) | 85.2 (85.2-85.2) | - |
| per request | render:/table/100 | astro | default | 56 (56-60) | 0 (0-0) | 1.1 (1.1-1.1) | 0.0 (0.0-0.0) | - |
| per request | render:/table/100 | next | minimal | 84 (80-84) | 72 (71-74) | 4.1 (4.1-4.1) | 133.5 (133.5-133.5) | - |
| per request | render:/table/100 | next-pages | minimal | 68 (64-72) | 0 (0-0) | 2.4 (2.4-2.4) | 116.0 (116.0-116.0) | - |
| per request | render:/table/100 | putnami-web | minimal | 60 (56-60) | 0 (0-0) | 2.1 (2.1-2.1) | 108.4 (108.4-108.4) | - |
| per request | render:/table/100 | react-floor | default | 60 (56-60) | 0 (0-0) | 1.9 (1.9-1.9) | 65.2 (65.2-65.2) | - |
| per request | render:/table/100 | react-floor-node | default | 56 (56-60) | 0 (0-0) | 1.9 (1.9-1.9) | 65.2 (65.2-65.2) | - |
| per request | render:/table/100 | react-router | minimal | 80 (80-84) | 7 (7-9) | 4.6 (4.6-4.6) | 112.6 (112.6-112.6) | - |
| per request | render:/table/100 | tanstack-start | default | 64 (60-72) | 0 (0-0) | 2.7 (2.7-2.7) | 107.3 (107.3-107.3) | - |
| per request | render:/table/100 | vike | minimal | 68 (68-72) | 17 (16-17) | 2.2 (2.2-2.2) | 95.5 (95.5-95.5) | - |
| per request | render:/table/100 | waku | default | 72 (68-76) | 0 (0-0) | 4.4 (4.4-4.4) | 85.2 (85.2-85.2) | - |
| document | cache:/ | astro | default | 40 (40-40) | 0 (0-0) | 0.3 (0.3-0.3) | 0.0 (0.0-0.0) | - |
| document | cache:/ | next | minimal | 56 (52-60) | 71 (58-73) | 1.5 (1.5-1.5) | 133.5 (133.5-133.5) | - |
| document | cache:/ | next-cc | minimal | 60 (52-64) | 75 (74-76) | 1.5 (1.5-1.5) | 133.9 (133.9-133.9) | - |
| document | cache:/ | next-pages | minimal | 52 (48-56) | 44 (0-45) | 0.8 (0.8-0.8) | 116.0 (116.0-116.0) | - |
| document | cache:/ | putnami-web | minimal | 40 (40-44) | 0 (0-0) | 0.3 (0.3-0.3) | 0.0 (0.0-0.0) | - |
| document | cache:/ | react-floor | default | 40 (40-40) | 0 (0-0) | 0.3 (0.3-0.3) | 0.0 (0.0-0.0) | - |
| document | cache:/ | react-floor-node | default | 40 (40-40) | 0 (0-0) | 0.3 (0.3-0.3) | 0.0 (0.0-0.0) | - |
| document | cache:/ | react-router | minimal | 64 (60-68) | 9 (8-9) | 1.9 (1.9-1.9) | 111.7 (111.7-111.7) | - |
| document | cache:/ | tanstack-start | default | 52 (48-52) | 0 (0-0) | 0.9 (0.9-0.9) | 108.9 (108.9-108.9) | - |
| document | cache:/ | vike | minimal | 48 (48-56) | 16 (15-17) | 0.6 (0.6-0.6) | 95.5 (95.5-95.5) | - |
| document | cache:/ | waku | default | 52 (44-52) | 0 (0-0) | 1.8 (1.8-1.8) | 85.3 (85.3-85.3) | - |
| interactive | cache:/static | astro | default | 168 (164-172) | 5 (4-9) | 10.2 (10.2-10.2) | 67.5 (67.5-67.5) | yes |
| interactive | cache:/static | next | minimal | 184 (176-192) | 79 (78-82) | 28.6 (28.6-28.6) | 133.8 (133.8-133.8) | yes |
| interactive | cache:/static | next-cc | minimal | 180 (176-188) | 85 (83-86) | 28.6 (28.6-28.6) | 134.2 (134.2-134.2) | yes |
| interactive | cache:/static | next-pages | minimal | 172 (172-176) | 11 (5-13) | 16.3 (16.3-16.3) | 116.2 (116.2-116.2) | yes |
| interactive | cache:/static | putnami-web | minimal | 160 (152-164) | 0 (0-0) | 7.7 (7.7-7.7) | 84.5 (84.5-84.5) | yes |
| interactive | cache:/static | react-floor | default | 160 (156-164) | 0 (0-0) | 7.5 (7.5-7.5) | 64.3 (64.3-64.3) | yes |
| interactive | cache:/static | react-floor-node | default | 156 (156-160) | 0 (0-0) | 7.5 (7.5-7.5) | 64.3 (64.3-64.3) | yes |
| interactive | cache:/static | react-router | minimal | 216 (212-216) | 9 (7-9) | 27.3 (27.3-27.3) | 112.1 (112.1-112.1) | yes |
| interactive | cache:/static | tanstack-start | default | 208 (204-212) | 0 (0-32) | 19.4 (19.4-19.4) | 109.2 (109.2-109.2) | yes |
| interactive | cache:/static | vike | minimal | 176 (168-176) | 18 (17-19) | 16.2 (16.2-16.2) | 95.9 (95.9-95.9) | yes |
| interactive | cache:/static | waku | default | 184 (176-184) | 0 (0-19) | 28.7 (28.7-28.7) | 85.5 (85.5-85.5) | yes |
| interactive | cache:/user/cached | astro | default | 96 (88-100) | 9 (5-10) | 3.4 (3.4-3.4) | 67.5 (67.5-67.5) | yes |
| interactive | cache:/user/cached | next | minimal | 92 (92-96) | 0 (0-73) | 4.2 (4.2-4.2) | 133.8 (133.8-133.8) | yes |
| interactive | cache:/user/cached | next-cc | minimal | 92 (88-100) | 74 (73-74) | 4.8 (4.8-4.8) | 134.2 (134.2-134.2) | yes |
| interactive | cache:/user/cached | next-pages | minimal | 96 (92-100) | 0 (0-0) | 2.5 (2.5-2.5) | 116.2 (116.2-116.2) | yes |
| interactive | cache:/user/cached | putnami-web | minimal | 60 (60-64) | 0 (0-0) | 2.2 (2.2-2.2) | 109.2 (109.2-109.2) | yes |
| interactive | cache:/user/cached | react-floor | default | 60 (56-60) | 0 (0-0) | 1.2 (1.2-1.2) | 64.3 (64.3-64.3) | yes |
| interactive | cache:/user/cached | react-floor-node | default | 60 (56-60) | 0 (0-0) | 1.2 (1.2-1.2) | 64.3 (64.3-64.3) | yes |
| interactive | cache:/user/cached | react-router | minimal | 112 (96-112) | 9 (8-9) | 4.8 (4.8-4.8) | 112.3 (112.3-112.3) | yes |
| interactive | cache:/user/cached | tanstack-start | default | 92 (84-100) | 0 (0-0) | 2.9 (2.9-2.9) | 109.3 (109.3-109.3) | yes |
| interactive | cache:/user/cached | vike | minimal | 96 (96-100) | 17 (15-17) | 2.3 (2.3-2.3) | 95.9 (95.9-95.9) | yes |
| interactive | cache:/user/cached | waku | default | 80 (80-88) | 0 (0-0) | 4.5 (4.5-4.5) | 85.5 (85.5-85.5) | yes |

## cache-behavior, last round

Publication: the rebuild is paid by the `POST`, the first `GET` or the background; the `POST` is timed, never compared; rebuild CPU includes the `POST`; 64 readers: rebuild equivalents, about 1 for one rebuild, up to 64 for one per reader (web/SPEC.md, "Publication").

| subject | profile | wrong user | isr age p50 ms | headers of /user/cached | rebuilt by | post ms | first get ms | rebuild CPU µs | 64 readers: rebuild equivalents | 64 readers: p50 / max ms |
|---|---|---|---|---|---|---|---|---|---|---|
| astro | default | 0 | 2481.28 | `` | first-get | 1.68 | 23.96 | 3882 | 46.45 | 121.26 / 263.49 |
| next | default | 0 | 2706.18 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 3.73 | 98.52 | 83423 | 1.15 | 204.45 / 246.92 |
| next | minimal | 0 | 2724.24 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 3.76 | 101.38 | 82766 | 1.11 | 154.07 / 203.21 |
| next-cc | default | 0 | 2478.81 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 3.55 | 200.3 | 171266 | 1.03 | 272.7 / 301.13 |
| next-cc | minimal | 0 | 2471.17 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 3.46 | 190.96 | 166920 | 0.84 | 229.35 / 258.57 |
| next-pages | default | 0 | 2552.79 | `private, no-cache, no-store, max-age=0, must-revalidate` | post | 31.89 | 1.52 | 10712 | 2.54 | 42.04 / 86.42 |
| next-pages | minimal | 0 | 2536.15 | `private, no-cache, no-store, max-age=0, must-revalidate` | post | 30.72 | 1.26 | 9222 | 1.87 | 31.64 / 85.42 |
| putnami-web | bare | 0 | 2425.59 | `private, no-cache` | first-get | 1.47 | 25.43 | 6086 | 1.19 | 33.67 / 42.13 |
| putnami-web | default | 0 | 2380.54 | `private, no-cache` | first-get | 1.45 | 24.81 | 5515 | 1.58 | 36.77 / 46.35 |
| putnami-web | minimal | 0 | 2428.88 | `private, no-cache` | first-get | 1.33 | 24.79 | 5832 | 1.26 | 33.19 / 42.12 |
| react-floor | default | 0 | 2419.62 | `` | first-get | 0.85 | 22.72 | 3316 | 2.02 | 30.96 / 38.98 |
| react-floor-node | default | 0 | 2429.55 | `` | first-get | 0.98 | 22.89 | 2443 | 0.76 | 31.64 / 41.54 |
| react-router | default | 0 | 27.31 | `private, max-age=60` | first-get | 1.88 | 27.3 | 2354 | 4.02 | 353.38 / 448.23 |
| react-router | minimal | 0 | 27.38 | `private, max-age=60` | first-get | 1.72 | 27.12 | 1684 | 3.91 | 382.35 / 451.99 |
| tanstack-start | default | 0 | 25.07 | `private, max-age=60` | first-get | 1.37 | 24.61 | 650 | 13.0 | 153.13 / 316.93 |
| vike | default | 0 | 26.18 | `no-store, max-age=0` | first-get | 1.56 | 28.08 | 164 | -9.47 | 254.79 / 539.69 |
| vike | minimal | 0 | 26.24 | `no-store, max-age=0` | first-get | 1.43 | 28.12 | 654 | 8.32 | 261.86 / 560.87 |
| waku | default | 0 | 2513.95 | `` | first-get | 1.66 | 56.93 | 8556 | 26.87 | 1092.17 / 1817.43 |

## cache-behavior: the answer to If-None-Match, last round

One request per page with the `ETag` of its last answer: `304`, a full `200`, or `no etag` when the page sends none. The runtime load sends no `If-None-Match`: there, every answer is a full `200` (web/SPEC.md, "Pairs").

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro | default | 304 | 304 | no etag | no etag | no etag | no etag |
| next | default | 304 | 304 | 304 | 304 | no etag | no etag |
| next | minimal | no etag | no etag | no etag | no etag | no etag | no etag |
| next-cc | default | 304 | 304 | no etag | 304 | no etag | no etag |
| next-cc | minimal | no etag | no etag | no etag | no etag | no etag | no etag |
| next-pages | default | 304 | 304 | 304 | 304 | 304 | 304 |
| next-pages | minimal | no etag | no etag | no etag | no etag | no etag | no etag |
| putnami-web | bare | 304 | 304 | 304 | 304 | no etag | no etag |
| putnami-web | default | 304 | 304 | 304 | 304 | no etag | no etag |
| putnami-web | minimal | 304 | 304 | 304 | 304 | no etag | no etag |
| react-floor | default | no etag | no etag | no etag | no etag | no etag | no etag |
| react-floor-node | default | no etag | no etag | no etag | no etag | no etag | no etag |
| react-router | default | 304 | no etag | no etag | no etag | no etag | no etag |
| react-router | minimal | no etag | no etag | no etag | no etag | no etag | no etag |
| tanstack-start | default | no etag | no etag | no etag | no etag | no etag | no etag |
| vike | default | 304 | 304 | no etag | no etag | no etag | no etag |
| vike | minimal | no etag | no etag | no etag | no etag | no etag | no etag |
| waku | default | no etag | no etag | no etag | no etag | no etag | no etag |

## startup, median of the rounds' medians (min-max)

| subject | profile | start_to_ready ms | start_to_first_query ms | first_request ms | memory_idle MiB |
|---|---|---|---|---|---|
| astro | default | 180.8 (177.6-182.6) | 204.3 (201.6-206.3) | 23.9 (23.5-24.3) | 30.9 (30.7-31.1) |
| next | minimal | 434.5 (431.9-438.4) | 515.4 (511.9-521.8) | 82.1 (78.2-86.4) | 48.8 (48.8-49.2) |
| next-cc | minimal | 462.8 (458.0-466.6) | 514.6 (507.4-521.3) | 52.9 (48.5-54.0) | 48.6 (48.5-48.7) |
| next-pages | minimal | 396.3 (393.5-399.0) | 422.4 (419.2-425.5) | 26.1 (25.5-26.6) | 42.5 (42.3-42.7) |
| putnami-web | minimal | 25.6 (23.1-26.5) | 32.5 (30.7-33.5) | 7.3 (6.8-7.6) | 14.1 (13.9-14.6) |
| react-floor | default | 44.7 (44.5-44.9) | 51.1 (51.1-51.4) | 6.4 (6.3-6.6) | 10.3 (10.1-10.6) |
| react-floor-node | default | 91.5 (89.9-93.1) | 102.5 (101.0-104.1) | 11.0 (11.0-11.0) | 21.2 (21.1-21.5) |
| react-router | minimal | 239.1 (236.7-239.2) | 281.2 (277.1-282.6) | 42.1 (41.3-43.7) | 34.8 (34.5-35.0) |
| tanstack-start | default | 123.4 (120.8-127.7) | 152.8 (149.3-155.8) | 28.5 (28.1-28.8) | 25.4 (25.3-25.6) |
| vike | minimal | 266.9 (263.1-269.9) | 328.4 (325.5-332.8) | 63.2 (59.6-64.0) | 49.1 (48.9-49.2) |
| waku | default | 107.6 (106.4-108.8) | 158.6 (157.6-160.1) | 50.9 (50.4-51.1) | 26.8 (26.7-26.9) |

## invalid passes: 5

- vike/minimal runtime r1 render:/stream: 118 bodies of the wrong shape out of 118 sampled
- vike/minimal runtime r2 render:/stream: 126 bodies of the wrong shape out of 126 sampled
- vike/minimal runtime r3 render:/stream: 118 bodies of the wrong shape out of 118 sampled
- vike/minimal runtime r4 render:/stream: 127 bodies of the wrong shape out of 127 sampled
- vike/minimal runtime r5 render:/stream: 123 bodies of the wrong shape out of 123 sampled

## pass durations

| kind | passes | median s | total s |
|---|---|---|---|
| setup | 5 | 38 | 199 |
| isolation | 5 | 11 | 53 |
| build | 55 | 20 | 1221 |
| aa | 5 | 266 | 1331 |
| runtime | 180 | 158 | 20744 |
| cache-behavior | 40 | 66 | 2633 |
| timing | 63 | 6 | 410 |
| fixed-rate | 63 | 28 | 2508 |
| browser | 33 | 97 | 3104 |
| startup | 55 | 25 | 1414 |

Total: 560.3 min
