# Summary of 2026-12-07-web-bun

5 VMs, one A/A test each:

- r1 (browser, cache-behavior, fixed-rate, runtime, runtime-quota, startup, timing; rounds 1): A/A 10 valid passes of 10, gap between A and B 0.13% (at most 3%): passed, spread 5.64%
- r2 (browser, cache-behavior, fixed-rate, runtime, runtime-quota, startup, timing; rounds 2): A/A 10 valid passes of 10, gap between A and B 0.08% (at most 3%): passed, spread 5.11%
- r3 (browser, cache-behavior, fixed-rate, runtime, runtime-quota, startup, timing; rounds 3): A/A 10 valid passes of 10, gap between A and B 0.88% (at most 3%): passed, spread 6.07%
- r4 (runtime, runtime-quota, startup; rounds 4): A/A 10 valid passes of 10, gap between A and B 0.03% (at most 3%): passed, spread 6.16%
- r5 (runtime, runtime-quota, startup; rounds 5): A/A 10 valid passes of 10, gap between A and B 0.49% (at most 3%): passed, spread 6.03%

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
| putnami-web-default-cache | 4/8 | 0/8 | 8/8 | 8/8 | 200 | 204 | none | 0 | 0.0 |
| putnami-web-default-render | 0/5 | 0/5 | 5/5 | 5/5 | 200 | 204 | none | 0 | 0.0 |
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
| astro-bun | default | 63 (62-64) | 110 (109-117) | 406 (403-451) | 2241 (2220-2417) | 243 (242-285) | 250 (247-275) |
| next-bun | minimal | 174 (172-190) | 1043 (967-1183) | 2538 (2402-2788) | 15632 (15608-17356) | 1293 (1258-1462) | 1325 (1278-1447) |
| next-cc-bun | minimal | - | - | - | - | - | - |
| next-pages-bun | minimal | 150 (147-153) | 487 (457-515) | 775 (766-884) | 2541 (2531-2871) | 490 (482-559) | 390 (385-454) |
| putnami-web | minimal | 10 (10-11) | 70 (68-72) | 330 (327-352) | 2030 (1993-2128) | 111 (109-115) | 182 (177-208) |
| react-floor | default | 8 (7-8) | 28 (28-29) | 224 (223-230) | 1966 (1930-2052) | 46 (46-48) | 88 (88-103) |
| react-router-bun | minimal | 75 (73-75) | 810 (797-854) | 2976 (2931-3064) | 22321 (21229-24805) | 1208 (1178-1295) | 1474 (1443-1682) |
| tanstack-start-bun | default | 19 (19-20) | 190 (187-201) | 574 (567-611) | 2955 (2843-3119) | 296 (292-316) | 405 (384-443) |
| vike-bun | minimal | 45 (44-46) | 416 (404-455) | 958 (947-999) | 4788 (4697-4990) | 495 (488-545) | - |
| waku-bun | default | 32 (31-33) | 443 (434-491) | 1604 (1569-1804) | 12570 (12270-14318) | 572 (568-637) | 766 (757-854) |

## part A, runtime: peak_rps, median (min-max)

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 15981 (15679-16247) | 9097 (8560-9186) | 2458 (2218-2480) | 446 (413-449) | 4122 (3503-4133) | 2947 (2819-2963) |
| next-bun | minimal | 5742 (5247-5819) | 958 (845-1033) | 394 (358-415) | 64 (57-64) | 773 (684-795) | 754 (690-782) |
| next-cc-bun | minimal | - | - | - | - | - | - |
| next-pages-bun | minimal | 6651 (6555-6798) | 2053 (1941-2189) | 1290 (1132-1306) | 393 (348-395) | 2039 (1787-2072) | 2259 (2011-2289) |
| putnami-web | minimal | 102369 (95109-103910) | 14337 (13980-14681) | 3034 (2837-3060) | 492 (469-502) | 9004 (8664-9137) | 2867 (2814-2884) |
| react-floor | default | 131465 (125749-135080) | 35628 (34005-35866) | 4474 (4357-4491) | 508 (486-516) | 21758 (20975-21826) | 2943 (2936-2946) |
| react-router-bun | minimal | 13399 (13320-13708) | 1234 (1170-1255) | 335 (326-341) | 45 (40-47) | 828 (772-848) | 678 (595-693) |
| tanstack-start-bun | default | 52194 (49905-53667) | 5269 (4968-5339) | 1741 (1637-1762) | 338 (320-351) | 3382 (3162-3428) | 2291 (2141-2380) |
| vike-bun | minimal | 22393 (21741-22596) | 2405 (2197-2473) | 1043 (1001-1054) | 209 (200-213) | 2021 (1834-2049) | - |
| waku-bun | default | 31147 (30486-31847) | 2259 (2038-2303) | 623 (554-636) | 79 (70-82) | 1746 (1569-1759) | 1306 (1171-1321) |

## part A, runtime: memory_under_load, median (min-max)

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 56 (54-57) | 64 (63-67) | 76 (74-77) | 116 (115-118) | 77 (74-79) | 71 (69-72) |
| next-bun | minimal | 129 (127-132) | 222 (216-233) | 235 (226-237) | 454 (390-498) | 219 (216-221) | 226 (218-231) |
| next-cc-bun | minimal | - | - | - | - | - | - |
| next-pages-bun | minimal | 119 (118-121) | 153 (151-155) | 165 (161-176) | 208 (200-219) | 154 (153-170) | 160 (158-173) |
| putnami-web | minimal | 21 (20-21) | 43 (42-44) | 55 (54-57) | 91 (90-92) | 54 (53-55) | 57 (55-58) |
| react-floor | default | 19 (19-20) | 30 (30-34) | 40 (38-41) | 65 (63-67) | 35 (34-35) | 46 (44-46) |
| react-router-bun | minimal | 59 (53-66) | 107 (104-109) | 97 (95-99) | 150 (149-158) | 92 (89-94) | 99 (98-103) |
| tanstack-start-bun | default | 27 (26-28) | 65 (64-66) | 59 (59-60) | 90 (88-93) | 71 (71-72) | 70 (68-72) |
| vike-bun | minimal | 29 (29-30) | 87 (83-90) | 89 (85-93) | 81 (79-84) | 88 (87-90) | - |
| waku-bun | default | 27 (27-31) | 53 (52-56) | 72 (71-72) | 216 (199-220) | 59 (56-61) | 78 (77-83) |

## part A, runtime-quota: cpu_per_request, median (min-max)

| subject | profile | / | /table/1000 |
|---|---|---|---|
| putnami-web | minimal | 70 (69-73) | 2088 (2066-2221) |
| react-floor | default | 29 (28-30) | 1982 (1964-2090) |

## part A, runtime-quota: peak_rps, median (min-max)

| subject | profile | / | /table/1000 |
|---|---|---|---|
| putnami-web | minimal | 14237 (13628-14407) | 479 (450-484) |
| react-floor | default | 34838 (33279-35189) | 505 (478-509) |

## part A, runtime-quota: memory_under_load, median (min-max)

| subject | profile | / | /table/1000 |
|---|---|---|---|
| putnami-web | minimal | 45 (44-45) | 99 (98-103) |
| react-floor | default | 31 (30-31) | 70 (69-71) |

## part A, fixed-rate: latency_p50 ms

| subject | profile | / | /table/1000 |
|---|---|---|---|
| astro-bun | default | 0.19 (0.19-0.22) | 2.38 (2.34-3.12) |
| next-bun | minimal | 1.05 (1.04-1.14) | 11.64 (10.33-13.23) |
| next-cc-bun | minimal | - | - |
| next-pages-bun | minimal | 0.41 (0.41-0.46) | 2.33 (2.28-3.10) |
| putnami-web | minimal | 0.09 (0.09-0.11) | 2.13 (2.11-2.63) |
| react-floor | default | 0.05 (0.05-0.06) | 2.00 (1.99-2.43) |
| react-router-bun | minimal | 0.97 (0.96-1.06) | 31.81 (31.72-35.76) |
| tanstack-start-bun | default | 0.21 (0.21-0.24) | 2.78 (2.77-3.52) |
| vike-bun | minimal | 0.46 (0.46-0.52) | 4.25 (4.24-5.06) |
| waku-bun | default | 1.57 (1.55-1.62) | 13.22 (12.95-13.73) |

## part A, fixed-rate: latency_p99 ms

| subject | profile | / | /table/1000 |
|---|---|---|---|
| astro-bun | default | 0.45 (0.44-0.59) | 3.76 (3.74-4.83) |
| next-bun | minimal | 6.98 (5.13-9.98) | 37.89 (24.39-40.27) |
| next-cc-bun | minimal | - | - |
| next-pages-bun | minimal | 1.13 (0.79-1.67) | 6.41 (5.71-10.41) |
| putnami-web | minimal | 0.30 (0.29-0.42) | 5.14 (4.46-5.98) |
| react-floor | default | 0.11 (0.11-0.17) | 3.49 (2.73-3.77) |
| react-router-bun | minimal | 2.16 (2.08-3.17) | 41.21 (39.28-48.47) |
| tanstack-start-bun | default | 0.46 (0.46-0.60) | 8.92 (8.55-10.09) |
| vike-bun | minimal | 1.41 (1.39-1.83) | 15.35 (14.40-17.31) |
| waku-bun | default | 2.37 (2.27-2.96) | 18.31 (17.83-22.08) |

## part A, timing: ttfb ms

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 0.75 (0.55-0.77) | 1.09 (1.08-1.34) | 1.35 (1.19-1.51) | 2.38 (2.31-2.49) | 0.62 (0.60-0.67) | 0.46 (0.45-0.52) |
| next-bun | minimal | 1.54 (1.46-1.62) | 5.67 (5.67-5.68) | 7.18 (7.01-7.49) | 11.60 (11.55-13.78) | 3.06 (2.78-3.83) | 1.92 (1.83-1.98) |
| next-cc-bun | minimal | - | - | - | - | - | - |
| next-pages-bun | minimal | 1.25 (1.25-1.38) | 1.88 (1.62-2.96) | 2.70 (2.34-4.34) | 2.77 (2.65-2.84) | 0.87 (0.84-0.88) | 21.01 (21.00-21.17) |
| putnami-web | minimal | 0.05 (0.05-0.06) | 0.47 (0.45-0.51) | 0.95 (0.88-1.10) | 1.62 (1.56-1.66) | 0.33 (0.33-0.33) | 0.36 (0.36-0.43) |
| react-floor | default | 0.03 (0.03-0.03) | 0.15 (0.14-0.16) | 0.41 (0.41-0.42) | 1.79 (1.77-1.79) | 0.10 (0.10-0.10) | 0.18 (0.18-0.21) |
| react-router-bun | minimal | 0.93 (0.89-1.00) | 3.82 (3.76-3.85) | 3.31 (2.51-3.46) | 11.81 (11.24-12.76) | 1.00 (0.99-1.08) | 0.91 (0.88-1.09) |
| tanstack-start-bun | default | 0.12 (0.11-0.12) | 0.93 (0.92-0.97) | 1.77 (1.73-2.07) | 3.52 (3.41-3.72) | 0.65 (0.64-0.69) | 0.63 (0.63-0.73) |
| vike-bun | minimal | 0.15 (0.15-0.15) | 2.17 (1.95-2.27) | 3.56 (2.73-3.80) | 5.00 (4.98-5.08) | 0.82 (0.81-0.85) | 1.50 (1.43-1.62) |
| waku-bun | default | 0.13 (0.13-0.14) | 2.74 (2.71-2.75) | 3.96 (3.65-4.11) | 13.60 (12.83-14.85) | 1.86 (1.86-1.90) | 1.78 (1.76-1.92) |

## part A, timing: first_content ms

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 0.75 (0.55-0.77) | 1.09 (1.08-1.34) | 1.35 (1.19-1.51) | 2.38 (2.31-2.49) | 0.96 (0.93-1.05) | 0.46 (0.45-0.52) |
| next-bun | minimal | 1.54 (1.46-1.62) | 5.67 (5.67-5.68) | 7.18 (7.01-7.49) | 11.60 (11.55-13.78) | 3.06 (2.78-3.83) | 1.92 (1.83-1.98) |
| next-cc-bun | minimal | - | - | - | - | - | - |
| next-pages-bun | minimal | 1.25 (1.25-1.38) | 1.88 (1.62-2.96) | 2.70 (2.34-4.34) | 2.77 (2.65-2.84) | 0.87 (0.84-0.88) | 21.01 (21.00-21.17) |
| putnami-web | minimal | 0.05 (0.05-0.06) | 0.47 (0.45-0.51) | 0.95 (0.88-1.10) | 2.31 (2.17-2.32) | 0.33 (0.33-0.33) | 0.36 (0.36-0.43) |
| react-floor | default | 0.03 (0.03-0.03) | 0.15 (0.14-0.16) | 0.41 (0.41-0.42) | 1.79 (1.77-1.79) | 0.10 (0.10-0.10) | 0.18 (0.18-0.21) |
| react-router-bun | minimal | 0.93 (0.89-1.00) | 4.58 (4.29-4.75) | 4.93 (4.92-4.95) | 21.75 (21.69-23.36) | 1.40 (1.40-1.50) | 1.12 (1.12-1.33) |
| tanstack-start-bun | default | 0.12 (0.11-0.12) | 0.93 (0.92-0.97) | 1.77 (1.73-2.07) | 3.52 (3.41-3.72) | 0.65 (0.64-0.69) | 0.63 (0.63-0.73) |
| vike-bun | minimal | 0.15 (0.15-0.15) | 2.17 (1.95-2.27) | 3.56 (2.73-3.80) | 5.00 (4.98-5.08) | 0.82 (0.81-0.85) | 1.50 (1.43-1.62) |
| waku-bun | default | 0.13 (0.13-0.14) | 2.74 (2.71-2.75) | 3.96 (3.65-4.11) | 13.60 (12.83-14.85) | 1.86 (1.86-1.90) | 1.78 (1.76-1.92) |

## part A, timing: last_byte ms

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 0.78 (0.58-0.80) | 1.13 (1.11-1.44) | 1.38 (1.23-1.54) | 2.48 (2.42-2.60) | 0.97 (0.94-1.06) | 20.69 (20.69-20.78) |
| next-bun | minimal | 1.59 (1.49-1.66) | 5.70 (5.69-5.71) | 7.38 (7.30-7.64) | 12.29 (11.99-14.57) | 3.08 (2.81-3.85) | 21.48 (21.48-21.61) |
| next-cc-bun | minimal | - | - | - | - | - | - |
| next-pages-bun | minimal | 1.34 (1.31-1.41) | 2.13 (1.99-3.19) | 3.07 (2.37-4.46) | 2.97 (2.80-3.01) | 0.91 (0.88-0.91) | 21.03 (21.02-21.19) |
| putnami-web | minimal | 0.06 (0.06-0.06) | 0.48 (0.47-0.53) | 0.97 (0.91-1.12) | 2.40 (2.25-2.42) | 0.35 (0.35-0.35) | 21.55 (21.54-21.64) |
| react-floor | default | 0.04 (0.04-0.04) | 0.16 (0.15-0.17) | 0.42 (0.42-0.45) | 1.94 (1.92-1.94) | 0.11 (0.11-0.12) | 21.35 (21.33-21.40) |
| react-router-bun | minimal | 0.96 (0.92-1.04) | 4.59 (4.31-4.76) | 5.00 (4.96-5.07) | 22.15 (22.07-23.82) | 1.42 (1.41-1.51) | 23.02 (22.96-23.19) |
| tanstack-start-bun | default | 0.12 (0.12-0.12) | 0.95 (0.94-0.99) | 1.80 (1.75-2.10) | 3.70 (3.58-3.88) | 0.68 (0.66-0.70) | 21.61 (21.60-21.68) |
| vike-bun | minimal | 0.16 (0.15-0.16) | 2.18 (1.96-2.28) | 3.59 (2.75-3.83) | 5.21 (5.14-5.24) | 0.83 (0.82-0.86) | 21.48 (21.39-21.59) |
| waku-bun | default | 0.14 (0.14-0.15) | 2.76 (2.72-2.76) | 4.03 (3.70-4.17) | 14.05 (13.23-15.33) | 1.88 (1.87-1.92) | 22.96 (22.95-23.12) |

## part B, runtime: cpu_per_request, median (min-max)

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 53 (53-56) | 80 (80-88) | 133 (131-157) | 129 (126-147) | 493 (485-606) | 474 (469-587) |
| next-bun | minimal | 157 (154-162) | 387 (314-413) | 237 (229-257) | 274 (260-281) | 2976 (2973-3437) | 2646 (2624-3046) |
| next-cc-bun | minimal | 158 (153-165) | 358 (348-408) | 18816 (17761-21138) | 262 (252-275) | 4102 (3899-4806) | 3223 (3172-3681) |
| next-pages-bun | minimal | 75 (74-86) | 438 (287-472) | 165 (162-178) | 677 (182-872) | 751 (730-913) | 713 (699-876) |
| putnami-web | minimal | 18 (18-19) | 31 (30-31) | 46 (46-47) | 28 (28-29) | 23 (23-25) | 342 (339-402) |
| react-floor | default | 9 (9-9) | 20 (20-20) | 20 (20-21) | 20 (20-21) | 13 (12-13) | 213 (208-236) |
| react-router-bun | minimal | 55 (54-58) | 20878 (20388-23714) | 21416 (20583-23458) | 21721 (21152-24152) | 3293 (3247-3557) | 3192 (3156-3411) |
| tanstack-start-bun | default | 182 (180-198) | 2852 (2818-3121) | 2860 (2807-3181) | 2865 (2807-3133) | 576 (571-656) | 563 (555-638) |
| vike-bun | minimal | 109 (109-111) | 228 (225-249) | 5339 (5295-5932) | 5179 (5153-5802) | 991 (976-1118) | 972 (949-1103) |
| waku-bun | default | 57 (57-60) | 97 (97-108) | 15983 (15641-17655) | 15713 (15162-17386) | 1805 (1799-2142) | 1469 (1437-1778) |

## part B, runtime: peak_rps, median (min-max)

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 18715 (17763-18826) | 12437 (11320-12560) | 7494 (6379-7629) | 7727 (6793-7914) | 1435 (1251-1466) | 1443 (1268-1453) |
| next-bun | minimal | 6379 (6149-6499) | 2579 (2419-3173) | 4209 (3895-4365) | 3631 (3552-3835) | 336 (290-336) | 377 (328-381) |
| next-cc-bun | minimal | 6304 (6065-6523) | 2791 (2445-2870) | 53 (47-56) | 3816 (3630-3972) | 244 (208-256) | 310 (272-315) |
| next-pages-bun | minimal | 13289 (11681-13498) | 2283 (2120-3482) | 6076 (5626-6185) | 1477 (1142-5478) | 1303 (1074-1345) | 1371 (1124-1395) |
| putnami-web | minimal | 55048 (53332-57080) | 32583 (32137-33067) | 21595 (21021-21875) | 35095 (34200-35439) | 42808 (39658-43543) | 2459 (2176-2466) |
| react-floor | default | 112704 (106439-117314) | 50697 (48746-51199) | 49294 (48565-49900) | 49004 (47426-50223) | 79931 (75302-80433) | 2868 (2723-2904) |
| react-router-bun | minimal | 18136 (17320-18377) | 47 (42-48) | 46 (42-48) | 45 (41-47) | 283 (265-287) | 291 (275-293) |
| tanstack-start-bun | default | 5478 (5055-5518) | 348 (318-349) | 343 (313-348) | 348 (319-351) | 1713 (1504-1733) | 1762 (1539-1790) |
| vike-bun | minimal | 9158 (9014-9201) | 4391 (4020-4440) | 186 (168-187) | 191 (172-191) | 983 (883-991) | 1006 (892-1023) |
| waku-bun | default | 17494 (16664-17620) | 10249 (9250-10320) | 63 (57-64) | 64 (58-66) | 554 (466-555) | 681 (562-696) |

## part B, runtime: memory_under_load, median (min-max)

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 50 (49-51) | 61 (59-67) | 144 (133-151) | 72 (68-75) | 85 (84-86) | 79 (78-81) |
| next-bun | minimal | 134 (131-141) | 155 (153-171) | 170 (168-185) | 163 (153-165) | 274 (268-277) | 277 (273-281) |
| next-cc-bun | minimal | 137 (133-140) | 170 (160-174) | 482 (443-546) | 319 (286-386) | 312 (311-343) | 315 (314-318) |
| next-pages-bun | minimal | 117 (115-119) | 137 (134-143) | 151 (145-158) | 147 (134-154) | 182 (175-189) | 182 (175-191) |
| putnami-web | minimal | 24 (24-27) | 22 (19-22) | 41 (38-43) | 24 (24-26) | 83 (82-83) | 124 (123-126) |
| react-floor | default | 21 (19-22) | 15 (15-15) | 28 (27-29) | 18 (18-19) | 33 (32-33) | 52 (51-52) |
| react-router-bun | minimal | 52 (52-59) | 156 (151-164) | 196 (188-254) | 157 (153-175) | 117 (113-118) | 107 (102-110) |
| tanstack-start-bun | default | 67 (67-69) | 97 (94-99) | 95 (94-98) | 96 (94-100) | 66 (65-68) | 65 (62-66) |
| vike-bun | minimal | 27 (25-28) | 50 (43-53) | 83 (81-85) | 83 (82-84) | 89 (86-91) | 91 (89-92) |
| waku-bun | default | 24 (24-25) | 34 (33-36) | 305 (296-326) | 259 (253-261) | 138 (134-142) | 130 (127-132) |

## part B, fixed-rate: latency_p50 ms

| subject | profile | /static |
|---|---|---|
| astro-bun | default | 0.42 (0.41-0.45) |
| next-bun | minimal | 0.60 (0.58-0.63) |
| next-cc-bun | minimal | 0.59 (0.59-0.63) |
| next-pages-bun | minimal | 0.52 (0.52-0.55) |
| putnami-web | minimal | 0.31 (0.30-0.32) |
| react-floor | default | 0.26 (0.25-0.27) |
| react-router-bun | minimal | - |
| tanstack-start-bun | default | 24.18 (24.12-24.69) |
| vike-bun | minimal | 0.60 (0.60-0.65) |
| waku-bun | default | 0.44 (0.43-0.46) |

## part B, fixed-rate: latency_p99 ms

| subject | profile | /static |
|---|---|---|
| astro-bun | default | 0.72 (0.71-0.89) |
| next-bun | minimal | 1.22 (1.11-1.24) |
| next-cc-bun | minimal | 1.19 (1.09-1.31) |
| next-pages-bun | minimal | 0.90 (0.88-0.93) |
| putnami-web | minimal | 0.54 (0.50-0.54) |
| react-floor | default | 0.47 (0.45-0.49) |
| react-router-bun | minimal | - |
| tanstack-start-bun | default | 30.98 (30.25-33.28) |
| vike-bun | minimal | 1.33 (1.27-1.51) |
| waku-bun | default | 0.73 (0.68-0.76) |

## part B, timing: ttfb ms

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 0.33 (0.33-0.38) | 0.30 (0.29-0.30) | 0.41 (0.41-0.41) | 0.41 (0.39-0.42) | 21.70 (21.58-21.81) | 21.31 (21.29-21.60) |
| next-bun | minimal | 0.89 (0.78-0.98) | 0.87 (0.85-0.89) | 0.70 (0.67-0.72) | 0.62 (0.59-0.63) | 7.83 (7.35-7.92) | 23.68 (23.40-23.93) |
| next-cc-bun | minimal | 0.86 (0.86-1.02) | 0.82 (0.77-0.84) | 1.60 (1.56-1.93) | 0.62 (0.62-0.66) | 1.47 (1.43-1.53) | 1.13 (1.02-1.36) |
| next-pages-bun | minimal | 0.62 (0.55-0.62) | 0.83 (0.80-0.96) | 0.65 (0.61-0.70) | 0.52 (0.52-0.52) | 21.93 (21.86-22.50) | 21.51 (21.45-21.78) |
| putnami-web | minimal | 0.07 (0.07-0.07) | 0.09 (0.09-0.09) | 0.09 (0.08-0.09) | 0.09 (0.09-0.09) | 0.09 (0.08-0.09) | 21.19 (21.15-21.46) |
| react-floor | default | 0.03 (0.03-0.03) | 0.07 (0.07-0.07) | 0.07 (0.07-0.07) | 0.08 (0.07-0.08) | 0.04 (0.04-0.04) | 20.62 (20.60-20.72) |
| react-router-bun | minimal | 0.52 (0.46-0.57) | 32.78 (32.63-34.61) | 32.65 (32.56-33.38) | 31.11 (30.90-33.90) | 22.13 (22.11-22.59) | 22.05 (22.02-22.47) |
| tanstack-start-bun | default | 0.97 (0.96-1.05) | 23.84 (23.43-24.17) | 23.72 (23.54-24.04) | 23.18 (23.13-23.53) | 21.16 (21.11-21.29) | 21.11 (21.00-21.23) |
| vike-bun | minimal | 0.29 (0.28-0.31) | 0.36 (0.35-0.36) | 26.71 (26.60-27.59) | 25.42 (25.27-26.44) | 21.54 (21.49-21.71) | 21.50 (21.37-21.61) |
| waku-bun | default | 0.10 (0.10-0.10) | 0.12 (0.12-0.12) | 17.14 (16.79-17.39) | 16.45 (16.30-16.51) | 2.89 (2.84-3.01) | 24.71 (24.66-25.07) |

## part B, timing: first_content ms

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 0.33 (0.33-0.38) | 0.30 (0.29-0.30) | 0.41 (0.41-0.41) | 0.41 (0.39-0.42) | 21.70 (21.58-21.81) | 21.31 (21.29-21.60) |
| next-bun | minimal | 0.89 (0.78-0.98) | 0.87 (0.85-0.89) | 0.70 (0.67-0.72) | 0.62 (0.59-0.63) | 7.83 (7.35-7.92) | 23.68 (23.40-23.93) |
| next-cc-bun | minimal | 0.86 (0.86-1.02) | 0.82 (0.77-0.84) | 21.15 (17.96-23.62) | 0.62 (0.62-0.66) | 6.67 (6.59-7.17) | 24.71 (24.57-25.65) |
| next-pages-bun | minimal | 0.62 (0.55-0.62) | 0.83 (0.80-0.96) | 0.65 (0.61-0.70) | 0.52 (0.52-0.52) | 21.93 (21.86-22.50) | 21.51 (21.45-21.78) |
| putnami-web | minimal | 0.07 (0.07-0.07) | 0.09 (0.09-0.09) | 0.09 (0.08-0.09) | 0.09 (0.09-0.09) | 0.09 (0.08-0.09) | 21.23 (21.19-21.50) |
| react-floor | default | 0.03 (0.03-0.03) | 0.07 (0.07-0.07) | 0.07 (0.07-0.07) | 0.08 (0.07-0.08) | 0.04 (0.04-0.04) | 20.62 (20.60-20.72) |
| react-router-bun | minimal | 0.52 (0.46-0.57) | 42.99 (42.64-45.99) | 42.10 (41.91-43.70) | 42.40 (41.98-44.54) | 23.48 (23.39-24.00) | 23.42 (23.34-23.91) |
| tanstack-start-bun | default | 0.97 (0.96-1.05) | 23.84 (23.43-24.17) | 23.72 (23.54-24.04) | 23.18 (23.13-23.53) | 21.16 (21.11-21.29) | 21.11 (21.00-21.23) |
| vike-bun | minimal | 0.29 (0.28-0.31) | 0.38 (0.38-0.40) | 26.71 (26.60-27.59) | 25.42 (25.27-26.44) | 21.54 (21.49-21.71) | 21.50 (21.37-21.61) |
| waku-bun | default | 0.11 (0.11-0.11) | 0.15 (0.15-0.15) | 17.14 (16.79-17.39) | 16.45 (16.30-16.51) | 2.89 (2.84-3.01) | 24.71 (24.66-25.07) |

## part B, timing: last_byte ms

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro-bun | default | 0.35 (0.35-0.41) | 0.38 (0.38-0.39) | 0.50 (0.50-0.50) | 0.51 (0.48-0.51) | 21.73 (21.61-21.84) | 21.34 (21.31-21.63) |
| next-bun | minimal | 0.93 (0.83-1.04) | 1.29 (1.24-1.30) | 1.12 (1.09-1.13) | 1.02 (1.01-1.04) | 8.07 (7.51-8.11) | 23.73 (23.46-23.97) |
| next-cc-bun | minimal | 0.93 (0.93-1.05) | 1.23 (1.22-1.26) | 21.70 (18.43-24.11) | 1.03 (1.02-1.10) | 6.79 (6.71-7.29) | 24.74 (24.60-25.68) |
| next-pages-bun | minimal | 0.63 (0.56-0.64) | 1.02 (0.96-1.10) | 0.81 (0.75-0.86) | 0.68 (0.67-0.68) | 21.95 (21.89-22.55) | 21.54 (21.48-21.80) |
| putnami-web | minimal | 0.08 (0.08-0.08) | 0.14 (0.13-0.14) | 0.14 (0.14-0.14) | 0.14 (0.14-0.14) | 0.10 (0.10-0.11) | 21.25 (21.20-21.52) |
| react-floor | default | 0.04 (0.04-0.04) | 0.10 (0.10-0.10) | 0.10 (0.10-0.11) | 0.11 (0.10-0.11) | 0.05 (0.05-0.05) | 20.63 (20.61-20.73) |
| react-router-bun | minimal | 0.56 (0.53-0.60) | 43.44 (43.05-46.47) | 42.52 (42.32-44.25) | 42.83 (42.40-45.04) | 23.52 (23.43-24.03) | 23.47 (23.38-23.95) |
| tanstack-start-bun | default | 0.99 (0.98-1.06) | 23.99 (23.58-24.53) | 23.87 (23.69-24.27) | 23.34 (23.28-23.69) | 21.19 (21.14-21.33) | 21.14 (21.04-21.28) |
| vike-bun | minimal | 0.31 (0.30-0.32) | 0.57 (0.56-0.58) | 26.85 (26.76-27.75) | 25.59 (25.41-26.60) | 21.57 (21.51-21.73) | 21.52 (21.41-21.64) |
| waku-bun | default | 0.12 (0.12-0.12) | 0.54 (0.54-0.55) | 17.80 (17.26-17.86) | 16.98 (16.77-17.10) | 2.95 (2.89-3.07) | 24.75 (24.70-25.10) |

## part A, from React to the defaults: runtime cpu_per_request µs, median (min-max)

| subject | step | / | /table/1000 |
|---|---|---|---|
| next-bun | react-floor default | 28 (28-29) | 1966 (1930-2052) |
| next-bun | next-bun minimal | 1043 (967-1183) | 15632 (15608-17356) |
| next-bun | next-bun default | 996 (957-1203) | 15606 (15602-17382) |
| next-pages-bun | react-floor default | 28 (28-29) | 1966 (1930-2052) |
| next-pages-bun | next-pages-bun minimal | 487 (457-515) | 2541 (2531-2871) |
| next-pages-bun | next-pages-bun default | 464 (456-507) | 2777 (2668-2968) |
| putnami-web | react-floor default | 28 (28-29) | 1966 (1930-2052) |
| putnami-web | putnami-web bare | 68 (68-72) | 2056 (2029-2205) |
| putnami-web | putnami-web minimal | 70 (68-72) | 2030 (1993-2128) |
| putnami-web | putnami-web default | 88 (87-95) | 2129 (2109-2295) |
| react-router-bun | react-floor default | 28 (28-29) | 1966 (1930-2052) |
| react-router-bun | react-router-bun minimal | 810 (797-854) | 22321 (21229-24805) |
| react-router-bun | react-router-bun default | 880 (864-945) | 21062 (20734-24329) |
| vike-bun | react-floor default | 28 (28-29) | 1966 (1930-2052) |
| vike-bun | vike-bun minimal | 416 (404-455) | 4788 (4697-4990) |
| vike-bun | vike-bun default | 414 (401-446) | 4839 (4675-5072) |

## part A, price of the defaults: runtime cpu_per_request µs, difference of the medians

| subject | profiles | / | /table/1000 |
|---|---|---|---|
| next-bun | default − minimal | -48 | -26 |
| next-pages-bun | default − minimal | -23 | +236 |
| putnami-web | default − minimal | +18 | +100 |
| putnami-web | minimal − bare | +1 | -26 |
| react-router-bun | default − minimal | +69 | -1259 |
| vike-bun | default − minimal | -1 | +51 |

## part B, from React to the defaults: runtime cpu_per_request µs, median (min-max)

| subject | step | /static | /user/live |
|---|---|---|---|
| next-bun | react-floor default | 20 (20-20) | 213 (208-236) |
| next-bun | next-bun minimal | 387 (314-413) | 2646 (2624-3046) |
| next-bun | next-bun default | 971 (961-1011) | 2783 (2705-3277) |
| next-cc-bun | react-floor default | 20 (20-20) | 213 (208-236) |
| next-cc-bun | next-cc-bun minimal | 358 (348-408) | 3223 (3172-3681) |
| next-cc-bun | next-cc-bun default | 998 (973-1012) | 3779 (3322-4013) |
| next-pages-bun | react-floor default | 20 (20-20) | 213 (208-236) |
| next-pages-bun | next-pages-bun minimal | 438 (287-472) | 713 (699-876) |
| next-pages-bun | next-pages-bun default | 444 (433-463) | 732 (664-815) |
| putnami-web | react-floor default | 20 (20-20) | 213 (208-236) |
| putnami-web | putnami-web bare | 30 (30-31) | 367 (365-412) |
| putnami-web | putnami-web minimal | 31 (30-31) | 342 (339-402) |
| putnami-web | putnami-web default | 38 (37-39) | 401 (399-453) |
| react-router-bun | react-floor default | 20 (20-20) | 213 (208-236) |
| react-router-bun | react-router-bun minimal | 20878 (20388-23714) | 3192 (3156-3411) |
| react-router-bun | react-router-bun default | 21368 (21236-23562) | 3422 (3291-3608) |
| vike-bun | react-floor default | 20 (20-20) | 213 (208-236) |
| vike-bun | vike-bun minimal | 228 (225-249) | 972 (949-1103) |
| vike-bun | vike-bun default | 236 (227-246) | 1032 (991-1141) |

## part B, price of the defaults: runtime cpu_per_request µs, difference of the medians

| subject | profiles | /static | /user/live |
|---|---|---|---|
| next-bun | default − minimal | +583 | +137 |
| next-cc-bun | default − minimal | +640 | +555 |
| next-pages-bun | default − minimal | +7 | +20 |
| putnami-web | default − minimal | +7 | +59 |
| putnami-web | minimal − bare | +1 | -25 |
| react-router-bun | default − minimal | +490 | +230 |
| vike-bun | default − minimal | +8 | +60 |

## browser, median of the rounds

Compare the pages of one class at a time (web/SPEC.md, "Page classes").

| class | page | subject | profile | lcp ms | tbt ms | html KiB gzip | js KiB gzip | hydrated |
|---|---|---|---|---|---|---|---|---|
| per request | render:/ | astro-bun | default | 44 (40-44) | 0 (0-0) | 0.4 (0.4-0.4) | 0.0 (0.0-0.0) | - |
| per request | render:/ | next-bun | minimal | 64 (64-80) | 70 (61-71) | 1.5 (1.5-1.5) | 133.5 (133.5-133.5) | - |
| per request | render:/ | next-pages-bun | minimal | 60 (56-64) | 0 (0-0) | 0.8 (0.8-0.8) | 116.0 (116.0-116.0) | - |
| per request | render:/ | putnami-web | minimal | 44 (44-48) | 0 (0-0) | 0.5 (0.5-0.5) | 108.3 (108.3-108.3) | - |
| per request | render:/ | react-floor | default | 44 (40-48) | 0 (0-0) | 0.4 (0.4-0.4) | 65.2 (65.2-65.2) | - |
| per request | render:/ | react-router-bun | minimal | 64 (60-76) | 8 (7-9) | 1.9 (1.9-1.9) | 112.5 (112.5-112.5) | - |
| per request | render:/ | tanstack-start-bun | default | 52 (44-56) | 0 (0-0) | 0.9 (0.9-0.9) | 107.3 (107.3-107.3) | - |
| per request | render:/ | vike-bun | minimal | 56 (52-56) | 16 (15-18) | 0.6 (0.6-0.6) | 95.5 (95.5-95.5) | - |
| per request | render:/ | waku-bun | default | 56 (52-56) | 0 (0-0) | 1.7 (1.7-1.7) | 85.2 (85.2-85.2) | - |
| per request | render:/table/100 | astro-bun | default | 56 (52-60) | 0 (0-0) | 1.1 (1.1-1.1) | 0.0 (0.0-0.0) | - |
| per request | render:/table/100 | next-bun | minimal | 84 (76-88) | 69 (0-77) | 4.1 (4.1-4.1) | 133.5 (133.5-133.5) | - |
| per request | render:/table/100 | next-pages-bun | minimal | 68 (64-72) | 0 (0-0) | 2.4 (2.4-2.4) | 116.0 (116.0-116.0) | - |
| per request | render:/table/100 | putnami-web | minimal | 56 (56-64) | 0 (0-0) | 2.1 (2.1-2.1) | 108.4 (108.4-108.4) | - |
| per request | render:/table/100 | react-floor | default | 56 (52-60) | 0 (0-0) | 1.9 (1.9-1.9) | 65.2 (65.2-65.2) | - |
| per request | render:/table/100 | react-router-bun | minimal | 80 (76-100) | 7 (0-8) | 4.6 (4.6-4.6) | 112.6 (112.6-112.6) | - |
| per request | render:/table/100 | tanstack-start-bun | default | 60 (56-68) | 0 (0-0) | 2.7 (2.7-2.7) | 107.3 (107.3-107.3) | - |
| per request | render:/table/100 | vike-bun | minimal | 68 (64-76) | 16 (15-19) | 2.2 (2.2-2.2) | 95.5 (95.5-95.5) | - |
| per request | render:/table/100 | waku-bun | default | 68 (68-76) | 0 (0-0) | 4.4 (4.4-4.4) | 85.2 (85.2-85.2) | - |
| document | cache:/ | astro-bun | default | 40 (40-44) | 0 (0-0) | 0.3 (0.3-0.3) | 0.0 (0.0-0.0) | - |
| document | cache:/ | next-bun | minimal | 56 (56-64) | 72 (69-76) | 1.5 (1.5-1.5) | 133.5 (133.5-133.5) | - |
| document | cache:/ | next-cc-bun | minimal | 56 (52-64) | 75 (75-79) | 1.5 (1.5-1.5) | 133.9 (133.9-133.9) | - |
| document | cache:/ | next-pages-bun | minimal | 52 (52-60) | 0 (0-0) | 0.8 (0.8-0.8) | 116.0 (116.0-116.0) | - |
| document | cache:/ | putnami-web | minimal | 40 (40-44) | 0 (0-0) | 0.3 (0.3-0.3) | 0.0 (0.0-0.0) | - |
| document | cache:/ | react-floor | default | 40 (40-40) | 0 (0-0) | 0.3 (0.3-0.3) | 0.0 (0.0-0.0) | - |
| document | cache:/ | react-router-bun | minimal | 64 (60-68) | 8 (8-10) | 1.9 (1.9-1.9) | 111.7 (111.7-111.7) | - |
| document | cache:/ | tanstack-start-bun | default | 48 (44-52) | 0 (0-0) | 0.9 (0.9-0.9) | 108.9 (108.9-108.9) | - |
| document | cache:/ | vike-bun | minimal | 56 (52-60) | 16 (16-18) | 0.6 (0.6-0.6) | 95.5 (95.5-95.5) | - |
| document | cache:/ | waku-bun | default | 44 (44-52) | 0 (0-0) | 1.8 (1.8-1.8) | 85.3 (85.3-85.3) | - |
| interactive | cache:/static | astro-bun | default | 168 (160-180) | 3 (3-5) | 10.2 (10.2-10.2) | 67.5 (67.5-67.5) | yes |
| interactive | cache:/static | next-bun | minimal | 184 (180-184) | 81 (78-86) | 28.6 (28.6-28.6) | 133.8 (133.8-133.8) | yes |
| interactive | cache:/static | next-cc-bun | minimal | 184 (172-192) | 84 (82-91) | 28.6 (28.6-28.6) | 134.2 (134.2-134.2) | yes |
| interactive | cache:/static | next-pages-bun | minimal | 172 (168-180) | 4 (3-7) | 16.3 (16.3-16.3) | 116.2 (116.2-116.2) | yes |
| interactive | cache:/static | putnami-web | minimal | 156 (156-164) | 0 (0-0) | 7.7 (7.7-7.7) | 84.5 (84.5-84.5) | yes |
| interactive | cache:/static | react-floor | default | 160 (152-164) | 0 (0-0) | 7.5 (7.5-7.5) | 64.3 (64.3-64.3) | yes |
| interactive | cache:/static | react-router-bun | minimal | 152 (136-156) | 14 (13-32) | 27.3 (27.3-27.3) | 112.1 (112.1-112.1) | yes |
| interactive | cache:/static | tanstack-start-bun | default | 204 (200-216) | 0 (0-31) | 19.4 (19.4-19.4) | 109.2 (109.2-109.2) | yes |
| interactive | cache:/static | vike-bun | minimal | 176 (168-180) | 17 (17-20) | 16.2 (16.2-16.2) | 95.9 (95.9-95.9) | yes |
| interactive | cache:/static | waku-bun | default | 180 (172-188) | 5 (0-5) | 28.7 (28.7-28.7) | 85.5 (85.5-85.5) | yes |
| interactive | cache:/user/cached | astro-bun | default | 92 (88-100) | 7 (0-8) | 3.4 (3.4-3.4) | 67.5 (67.5-67.5) | yes |
| interactive | cache:/user/cached | next-bun | minimal | 88 (84-88) | 0 (0-77) | 4.2 (4.2-4.2) | 133.8 (133.8-133.8) | yes |
| interactive | cache:/user/cached | next-cc-bun | minimal | 88 (80-96) | 72 (0-80) | 4.8 (4.8-4.8) | 134.2 (134.2-134.2) | yes |
| interactive | cache:/user/cached | next-pages-bun | minimal | 88 (88-96) | 0 (0-0) | 2.5 (2.5-2.5) | 116.2 (116.2-116.2) | yes |
| interactive | cache:/user/cached | putnami-web | minimal | 60 (56-64) | 0 (0-0) | 2.2 (2.2-2.2) | 109.2 (109.2-109.2) | yes |
| interactive | cache:/user/cached | react-floor | default | 56 (56-60) | 0 (0-0) | 1.2 (1.2-1.2) | 64.3 (64.3-64.3) | yes |
| interactive | cache:/user/cached | react-router-bun | minimal | 108 (104-116) | 8 (7-9) | 4.8 (4.8-4.8) | 112.3 (112.3-112.3) | yes |
| interactive | cache:/user/cached | tanstack-start-bun | default | 88 (84-108) | 0 (0-28) | 2.9 (2.9-2.9) | 109.3 (109.3-109.3) | yes |
| interactive | cache:/user/cached | vike-bun | minimal | 96 (96-100) | 16 (16-18) | 2.3 (2.3-2.3) | 95.9 (95.9-95.9) | yes |
| interactive | cache:/user/cached | waku-bun | default | 84 (76-92) | 0 (0-0) | 4.5 (4.5-4.5) | 85.5 (85.5-85.5) | yes |

## cache-behavior, last round

Publication: the rebuild is paid by the `POST`, the first `GET` or the background; the `POST` is timed, never compared; rebuild CPU includes the `POST`; 64 readers: rebuild equivalents, about 1 for one rebuild, up to 64 for one per reader (web/SPEC.md, "Publication").

| subject | profile | wrong user | isr age p50 ms | headers of /user/cached | rebuilt by | post ms | first get ms | rebuild CPU µs | 64 readers: rebuild equivalents | 64 readers: p50 / max ms |
|---|---|---|---|---|---|---|---|---|---|---|
| astro-bun | default | 0 | 2482.08 | `` | first-get | 1.79 | 23.65 | 5535 | 33.2 | 118.18 / 229.36 |
| next-bun | default | 0 | 2711.17 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 1.97 | 69.53 | 54477 | 0.89 | 125.48 / 174.13 |
| next-bun | minimal | 0 | 2734.64 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 3.06 | 73.43 | 58502 | 0.69 | 88.78 / 164.73 |
| next-cc-bun | default | 0 | 2507.88 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 2.53 | 103.55 | 87694 | 0.97 | 163.35 / 237.42 |
| next-cc-bun | minimal | 0 | 2461.14 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 8.75 | 127.58 | 113004 | 0.73 | 127.07 / 166.08 |
| next-pages-bun | default | 0 | 2498.66 | `private, no-cache, no-store, max-age=0, must-revalidate` | post | 26.51 | 1.05 | 7331 | 2.5 | 25.65 / 61.85 |
| next-pages-bun | minimal | 0 | 2490.91 | `private, no-cache, no-store, max-age=0, must-revalidate` | post | 27.81 | 1.01 | 8164 | 2.86 | 17.48 / 52.82 |
| putnami-web | bare | 0 | 2421.6 | `private, no-cache` | first-get | 0.91 | 24.42 | 5004 | 2.25 | 33.64 / 41.3 |
| putnami-web | default | 0 | 2422.5 | `private, no-cache` | first-get | 0.86 | 24.55 | 5744 | 1.42 | 35.06 / 44.93 |
| putnami-web | minimal | 0 | 2392.85 | `private, no-cache` | first-get | 1.34 | 24.62 | 6215 | 1.25 | 33.81 / 42.02 |
| react-floor | default | 0 | 2429.67 | `` | first-get | 0.91 | 22.8 | 2818 | 2.37 | 31.79 / 39.23 |
| react-router-bun | default | 0 | 73.23 | `private, max-age=60` | first-get | 1.22 | 75.06 | 6194 | 4.51 | 1775.56 / 1994.35 |
| react-router-bun | minimal | 0 | 80.05 | `private, max-age=60` | first-get | 1.64 | 79.48 | 4762 | -2.29 | 1843.39 / 2090.33 |
| tanstack-start-bun | default | 0 | 25.48 | `private, max-age=60` | first-get | 1.07 | 24.37 | 1134 | 4.81 | 133.89 / 253.53 |
| vike-bun | default | 0 | 25.97 | `no-store, max-age=0` | first-get | 0.73 | 26.48 | 2021 | 3.38 | 205.96 / 412.61 |
| vike-bun | minimal | 0 | 27.27 | `no-store, max-age=0` | first-get | 1.15 | 26.63 | 1637 | 8.23 | 226.8 / 460.37 |
| waku-bun | default | 0 | 2518.94 | `` | first-get | 1.2 | 49.54 | 6746 | 5.0 | 1175.12 / 1218.87 |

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
| astro-bun | default | 147.7 (145.7-151.2) | 162.9 (160.6-166.4) | 15.2 (14.9-15.4) | 21.4 (21.1-21.8) |
| next-bun | minimal | 484.5 (481.7-496.4) | 551.5 (549.2-567.2) | 67.8 (67.4-71.0) | 54.0 (53.9-54.2) |
| next-cc-bun | minimal | 525.5 (523.1-541.3) | 544.0 (541.8-561.1) | 18.4 (18.1-19.8) | 51.6 (51.5-51.7) |
| next-pages-bun | minimal | 419.9 (418.2-431.3) | 450.7 (449.0-462.6) | 30.9 (30.7-32.4) | 43.4 (43.3-44.0) |
| putnami-web | minimal | 25.6 (24.7-25.8) | 32.8 (32.2-33.5) | 7.6 (6.8-7.7) | 14.2 (14.1-14.4) |
| react-floor | default | 45.3 (45.1-45.9) | 51.9 (51.6-52.2) | 6.3 (6.3-6.6) | 10.2 (10.1-10.2) |
| react-router-bun | minimal | 186.2 (183.4-189.7) | 217.0 (212.8-220.0) | 30.8 (30.0-31.1) | 24.1 (24.1-24.4) |
| tanstack-start-bun | default | 95.0 (94.1-95.8) | 116.3 (115.5-117.3) | 21.2 (21.0-21.7) | 15.7 (15.6-16.3) |
| vike-bun | minimal | 97.3 (96.2-97.8) | 182.1 (180.3-184.9) | 84.9 (84.1-87.1) | 20.6 (20.3-20.6) |
| waku-bun | default | 43.2 (43.0-46.2) | 106.2 (104.8-110.1) | 62.9 (61.9-64.0) | 15.2 (14.4-15.5) |

## invalid passes: 8

- vike-bun/minimal runtime r1 render:/stream: 224 bodies of the wrong shape out of 224 sampled
- vike-bun/minimal runtime r2 render:/stream: 228 bodies of the wrong shape out of 228 sampled
- vike-bun/minimal runtime r3 render:/stream: 192 bodies of the wrong shape out of 192 sampled
- vike-bun/minimal runtime r4 render:/stream: 227 bodies of the wrong shape out of 227 sampled
- vike-bun/minimal runtime r5 render:/stream: 212 bodies of the wrong shape out of 212 sampled
- react-router-bun/minimal fixed-rate r1 cache:/static: 47.6 answers/s for a rate of 89
- react-router-bun/minimal fixed-rate r2 cache:/static: 48.1 answers/s for a rate of 89
- react-router-bun/minimal fixed-rate r3 cache:/static: 41.0 answers/s for a rate of 89

## pass durations

| kind | passes | median s | total s |
|---|---|---|---|
| setup | 5 | 39 | 198 |
| isolation | 5 | 10 | 51 |
| build | 50 | 28 | 2723 |
| aa | 5 | 266 | 1332 |
| runtime | 170 | 158 | 19184 |
| cache-behavior | 37 | 68 | 2667 |
| timing | 57 | 6 | 386 |
| fixed-rate | 57 | 29 | 2273 |
| browser | 30 | 97 | 2819 |
| startup | 50 | 25 | 1279 |

Total: 548.5 min
