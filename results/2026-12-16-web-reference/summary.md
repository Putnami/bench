# Summary of 2026-12-16-web-reference

5 VMs, one A/A test each:

- r1 (browser, cache-behavior, fixed-rate, runtime, runtime-quota, startup, timing; rounds 1): A/A 10 valid passes of 10, gap between A and B 0.45% (at most 3%): passed, spread 4.33%
- r2 (browser, cache-behavior, fixed-rate, runtime, runtime-quota, startup, timing; rounds 2): A/A 10 valid passes of 10, gap between A and B 0.74% (at most 3%): passed, spread 6.09%
- r3 (browser, cache-behavior, fixed-rate, runtime, runtime-quota, startup, timing; rounds 3): A/A 10 valid passes of 10, gap between A and B 0.06% (at most 3%): passed, spread 3.82%
- r4 (runtime, runtime-quota, startup; rounds 4): A/A 10 valid passes of 10, gap between A and B 0.34% (at most 3%): passed, spread 3.25%
- r5 (runtime, runtime-quota, startup; rounds 5): A/A 10 valid passes of 10, gap between A and B 0.59% (at most 3%): passed, spread 5.21%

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
| putnami-web-default-cache | 4/8 | 0/8 | 8/8 | 8/8 | 200 | 204 | br | 0 | 0.0 |
| putnami-web-default-render | 0/5 | 0/5 | 5/5 | 5/5 | 200 | 204 | br | 0 | 0.0 |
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
| astro | default | 128 (127-130) | 264 (258-315) | 778 (765-823) | 2645 (2577-2729) | 510 (508-643) | 339 (336-398) |
| next | minimal | 434 (423-456) | 1733 (1694-1874) | 4311 (4257-4407) | 27174 (25353-27372) | 2153 (2109-2239) | 2094 (2076-2170) |
| next-cc | minimal | - | - | - | - | - | - |
| next-pages | minimal | 202 (195-204) | 668 (657-715) | 1175 (1152-1235) | 4410 (4379-4496) | 699 (692-730) | 575 (567-611) |
| putnami-web | minimal | 10 (10-11) | 51 (51-53) | 276 (274-279) | 1915 (1905-1962) | 77 (77-81) | 146 (143-157) |
| react-floor | default | 8 (7-8) | 28 (28-29) | 224 (222-227) | 1945 (1922-2018) | 46 (46-47) | 88 (87-97) |
| react-floor-node | default | 13 (13-14) | 44 (43-45) | 263 (251-282) | 2273 (2238-2421) | 60 (59-61) | 104 (102-105) |
| react-router | minimal | 106 (102-109) | 606 (602-631) | 1318 (1311-1386) | 6110 (6048-6390) | 716 (711-758) | 813 (812-841) |
| tanstack-start | default | 36 (35-37) | 394 (374-452) | 786 (764-922) | 3596 (3376-4753) | 505 (473-558) | 532 (493-640) |
| vike | minimal | 103 (102-104) | 657 (638-777) | 1220 (1202-1930) | 5012 (4996-8320) | 712 (691-863) | 1420 (1399-1499) |
| waku | default | 79 (78-82) | 801 (797-867) | 2622 (2577-2790) | 22017 (21402-23344) | 935 (924-1005) | 1375 (1358-1409) |

## part A, runtime: peak_rps, median (min-max)

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro | default | 7818 (7689-7885) | 3786 (3170-3880) | 1284 (1215-1307) | 378 (367-388) | 1963 (1554-1969) | 2237 (2075-2245) |
| next | minimal | 2304 (2195-2364) | 577 (534-590) | 232 (227-235) | 37 (37-40) | 465 (447-474) | 478 (461-482) |
| next-cc | minimal | - | - | - | - | - | - |
| next-pages | minimal | 4943 (4911-5135) | 1498 (1399-1522) | 852 (810-868) | 227 (223-229) | 1431 (1370-1446) | 1719 (1635-1742) |
| putnami-web | minimal | 100300 (94962-102533) | 19431 (18774-19652) | 3621 (3588-3644) | 521 (509-524) | 12941 (12380-13024) | 2901 (2881-2912) |
| react-floor | default | 130779 (128341-133718) | 35191 (34455-35857) | 4472 (4408-4497) | 514 (495-519) | 21749 (21219-21964) | 2946 (2939-2949) |
| react-floor-node | default | 74715 (71334-78514) | 22936 (22295-23147) | 3805 (3548-3989) | 440 (413-447) | 16710 (16316-16999) | 3080 (3077-3084) |
| react-router | minimal | 9408 (9200-9811) | 1649 (1585-1661) | 759 (721-763) | 164 (157-166) | 1397 (1318-1408) | 1230 (1189-1232) |
| tanstack-start | default | 27493 (26828-28590) | 2536 (2213-2669) | 1272 (1085-1309) | 278 (211-297) | 1981 (1791-2115) | 1880 (1563-2030) |
| vike | minimal | 9676 (9579-9801) | 1522 (1287-1567) | 820 (518-832) | 200 (120-200) | 1404 (1159-1447) | 704 (667-715) |
| waku | default | 12732 (12248-12792) | 1249 (1153-1255) | 382 (359-388) | 46 (43-47) | 1070 (996-1083) | 727 (710-736) |

## part A, runtime: memory_under_load, median (min-max)

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro | default | 78 (77-79) | 96 (93-106) | 134 (130-137) | 158 (153-163) | 163 (158-167) | 157 (153-161) |
| next | minimal | 110 (108-111) | 127 (124-129) | 145 (142-154) | 208 (197-215) | 169 (160-171) | 166 (159-169) |
| next-cc | minimal | - | - | - | - | - | - |
| next-pages | minimal | 94 (93-94) | 129 (124-132) | 136 (130-138) | 130 (122-131) | 136 (131-139) | 130 (127-134) |
| putnami-web | minimal | 21 (21-21) | 41 (40-43) | 50 (50-51) | 87 (86-90) | 49 (46-50) | 51 (51-52) |
| react-floor | default | 19 (19-20) | 32 (29-33) | 39 (39-40) | 65 (65-66) | 34 (34-35) | 45 (45-46) |
| react-floor-node | default | 37 (36-37) | 64 (63-64) | 102 (96-110) | 110 (104-114) | 106 (100-109) | 109 (103-113) |
| react-router | minimal | 82 (81-83) | 106 (103-108) | 130 (127-131) | 131 (128-147) | 131 (130-146) | 133 (130-149) |
| tanstack-start | default | 75 (74-76) | 101 (101-103) | 113 (111-119) | 123 (112-129) | 124 (113-132) | 127 (115-133) |
| vike | minimal | 72 (71-73) | 99 (97-104) | 119 (108-120) | 138 (130-139) | 135 (130-138) | 143 (136-146) |
| waku | default | 77 (75-78) | 100 (95-104) | 108 (100-109) | 172 (160-181) | 121 (110-131) | 122 (110-131) |

## part A, runtime-quota: cpu_per_request, median (min-max)

| subject | profile | / | /table/1000 |
|---|---|---|---|
| putnami-web | minimal | 53 (52-53) | 1988 (1964-2052) |
| react-floor | default | 29 (29-29) | 1987 (1956-2041) |

## part A, runtime-quota: peak_rps, median (min-max)

| subject | profile | / | /table/1000 |
|---|---|---|---|
| putnami-web | minimal | 18815 (18751-19259) | 503 (487-509) |
| react-floor | default | 34850 (34090-34947) | 503 (490-511) |

## part A, runtime-quota: memory_under_load, median (min-max)

| subject | profile | / | /table/1000 |
|---|---|---|---|
| putnami-web | minimal | 44 (44-45) | 100 (98-100) |
| react-floor | default | 30 (30-32) | 71 (69-71) |

## part A, fixed-rate: latency_p50 ms

| subject | profile | / | /table/1000 |
|---|---|---|---|
| astro | default | 0.35 (0.34-0.35) | 2.54 (2.45-2.58) |
| next | minimal | 1.54 (1.51-1.56) | 23.24 (22.30-24.39) |
| next-cc | minimal | - | - |
| next-pages | minimal | 0.57 (0.56-0.58) | 4.04 (3.88-4.22) |
| putnami-web | minimal | 0.08 (0.07-0.09) | 2.07 (2.04-2.17) |
| react-floor | default | 0.05 (0.05-0.06) | 2.04 (2.03-2.24) |
| react-floor-node | default | 0.07 (0.06-0.07) | 2.32 (2.26-2.43) |
| react-router | minimal | 0.64 (0.63-0.65) | 5.36 (5.12-5.62) |
| tanstack-start | default | 0.37 (0.35-0.38) | 3.29 (3.20-3.31) |
| vike | minimal | 0.73 (0.71-0.74) | 4.71 (4.59-5.39) |
| waku | default | 1.93 (1.90-1.94) | 19.57 (19.31-20.57) |

## part A, fixed-rate: latency_p99 ms

| subject | profile | / | /table/1000 |
|---|---|---|---|
| astro | default | 3.23 (2.08-3.30) | 9.10 (6.11-9.55) |
| next | minimal | 52.82 (47.20-54.68) | 47.06 (45.95-50.14) |
| next-cc | minimal | - | - |
| next-pages | minimal | 11.65 (9.37-12.12) | 8.79 (8.58-9.65) |
| putnami-web | minimal | 0.28 (0.26-0.33) | 3.62 (3.21-5.01) |
| react-floor | default | 0.12 (0.10-0.13) | 3.06 (2.98-3.21) |
| react-floor-node | default | 0.11 (0.10-0.12) | 5.50 (5.29-5.92) |
| react-router | minimal | 9.78 (7.69-13.90) | 12.26 (9.53-12.55) |
| tanstack-start | default | 4.42 (4.09-4.68) | 6.49 (6.40-7.35) |
| vike | minimal | 4.76 (4.67-4.77) | 14.42 (14.39-15.21) |
| waku | default | 4.81 (4.52-4.95) | 32.04 (30.92-33.32) |

## part A, timing: ttfb ms

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro | default | 0.69 (0.66-0.69) | 1.16 (1.15-1.20) | 1.44 (1.35-1.44) | 2.79 (2.75-2.83) | 1.03 (1.02-1.04) | 0.63 (0.62-0.64) |
| next | minimal | 1.21 (1.20-1.26) | 3.77 (3.75-3.87) | 5.93 (5.73-5.97) | 27.89 (27.75-30.45) | 2.80 (2.78-2.97) | 2.41 (2.41-2.46) |
| next-cc | minimal | - | - | - | - | - | - |
| next-pages | minimal | 0.92 (0.88-0.96) | 1.48 (1.44-1.53) | 2.00 (1.93-2.04) | 4.40 (4.32-4.42) | 0.96 (0.94-0.97) | 21.29 (21.25-21.32) |
| putnami-web | minimal | 0.05 (0.05-0.05) | 0.38 (0.38-0.38) | 0.95 (0.92-0.97) | 1.43 (1.40-1.49) | 0.25 (0.23-0.25) | 0.32 (0.31-0.33) |
| react-floor | default | 0.03 (0.03-0.03) | 0.14 (0.14-0.15) | 0.38 (0.37-0.38) | 1.76 (1.74-1.76) | 0.10 (0.10-0.10) | 0.18 (0.18-0.20) |
| react-floor-node | default | 0.11 (0.10-0.11) | 0.33 (0.32-0.34) | 0.63 (0.61-0.66) | 2.32 (2.15-2.33) | 0.20 (0.20-0.20) | 0.28 (0.28-0.28) |
| react-router | minimal | 0.69 (0.69-0.69) | 1.84 (1.82-1.91) | 2.86 (2.60-3.22) | 5.25 (5.25-5.33) | 1.18 (1.16-1.20) | 1.05 (1.04-1.06) |
| tanstack-start | default | 0.44 (0.44-0.44) | 1.44 (1.44-1.49) | 2.02 (1.87-2.03) | 4.06 (4.04-4.13) | 0.82 (0.81-0.83) | 0.94 (0.86-0.98) |
| vike | minimal | 0.52 (0.51-0.52) | 1.85 (1.84-1.90) | 2.31 (2.21-2.32) | 5.07 (5.01-5.18) | 1.22 (1.22-1.24) | 1.78 (1.73-1.80) |
| waku | default | 0.46 (0.46-0.47) | 2.15 (2.05-2.22) | 3.15 (3.11-3.26) | 15.82 (14.95-16.62) | 1.22 (1.22-1.24) | 1.06 (1.05-1.08) |

## part A, timing: first_content ms

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro | default | 0.69 (0.66-0.69) | 1.16 (1.15-1.20) | 1.44 (1.35-1.44) | 2.79 (2.75-2.83) | 1.03 (1.02-1.04) | 0.63 (0.62-0.64) |
| next | minimal | 1.31 (1.30-1.35) | 3.84 (3.82-4.04) | 6.06 (5.81-6.10) | 28.47 (28.04-30.45) | 2.98 (2.86-3.03) | 2.46 (2.46-2.52) |
| next-cc | minimal | - | - | - | - | - | - |
| next-pages | minimal | 0.92 (0.88-0.96) | 1.48 (1.44-1.53) | 2.00 (1.93-2.04) | 4.40 (4.32-4.42) | 0.96 (0.94-0.97) | 21.29 (21.25-21.32) |
| putnami-web | minimal | 0.05 (0.05-0.05) | 0.38 (0.38-0.38) | 0.95 (0.92-0.97) | 2.04 (2.03-2.10) | 0.25 (0.23-0.25) | 0.32 (0.31-0.33) |
| react-floor | default | 0.03 (0.03-0.03) | 0.14 (0.14-0.15) | 0.38 (0.37-0.38) | 1.76 (1.74-1.76) | 0.10 (0.10-0.10) | 0.18 (0.18-0.20) |
| react-floor-node | default | 0.11 (0.10-0.11) | 0.33 (0.32-0.34) | 0.63 (0.61-0.66) | 2.32 (2.15-2.33) | 0.20 (0.20-0.20) | 0.28 (0.28-0.28) |
| react-router | minimal | 0.69 (0.69-0.69) | 1.84 (1.82-1.91) | 2.86 (2.60-3.22) | 5.25 (5.25-5.33) | 1.18 (1.16-1.20) | 1.05 (1.04-1.06) |
| tanstack-start | default | 0.44 (0.44-0.44) | 1.44 (1.44-1.49) | 2.02 (1.87-2.03) | 4.06 (4.04-4.13) | 0.82 (0.81-0.83) | 0.94 (0.86-0.98) |
| vike | minimal | 0.52 (0.51-0.52) | 1.85 (1.84-1.90) | 2.31 (2.21-2.32) | 5.07 (5.01-5.18) | 1.22 (1.22-1.24) | 1.78 (1.73-1.80) |
| waku | default | 0.46 (0.46-0.47) | 3.67 (3.38-3.75) | 4.59 (4.55-4.72) | 19.36 (18.70-19.50) | 2.54 (2.52-2.57) | 2.28 (2.28-2.28) |

## part A, timing: last_byte ms

| subject | profile | /health | / | /table/100 | /table/1000 | /nested/a/b/c | /stream |
|---|---|---|---|---|---|---|---|
| astro | default | 0.84 (0.84-0.85) | 1.28 (1.26-1.33) | 1.60 (1.57-1.62) | 3.25 (3.01-3.32) | 1.17 (1.10-1.19) | 21.22 (21.20-21.22) |
| next | minimal | 1.53 (1.51-1.57) | 4.05 (3.91-4.15) | 6.12 (5.91-6.18) | 29.38 (29.06-30.85) | 3.06 (2.94-3.11) | 22.09 (22.08-22.12) |
| next-cc | minimal | - | - | - | - | - | - |
| next-pages | minimal | 1.03 (1.00-1.06) | 1.65 (1.53-1.66) | 2.14 (2.03-2.19) | 4.56 (4.49-4.57) | 1.03 (1.01-1.05) | 21.35 (21.33-21.55) |
| putnami-web | minimal | 0.06 (0.06-0.06) | 0.40 (0.40-0.40) | 0.97 (0.94-0.99) | 2.15 (2.13-2.18) | 0.26 (0.25-0.27) | 21.53 (21.52-21.62) |
| react-floor | default | 0.04 (0.04-0.04) | 0.15 (0.15-0.16) | 0.40 (0.39-0.40) | 1.92 (1.89-1.93) | 0.11 (0.11-0.11) | 21.34 (21.33-21.35) |
| react-floor-node | default | 0.16 (0.16-0.17) | 0.40 (0.39-0.40) | 0.70 (0.67-0.72) | 2.47 (2.34-2.48) | 0.24 (0.24-0.25) | 20.70 (20.68-20.70) |
| react-router | minimal | 0.78 (0.78-0.81) | 2.05 (1.99-2.11) | 3.27 (2.86-3.48) | 6.09 (5.99-6.11) | 1.28 (1.25-1.30) | 21.03 (20.93-21.09) |
| tanstack-start | default | 0.53 (0.52-0.54) | 1.55 (1.53-1.55) | 2.08 (1.99-2.10) | 4.38 (4.33-4.43) | 0.88 (0.87-0.89) | 20.78 (20.77-20.90) |
| vike | minimal | 0.61 (0.60-0.62) | 1.93 (1.91-2.04) | 2.38 (2.28-2.39) | 5.49 (5.38-5.55) | 1.29 (1.28-1.30) | 21.89 (21.88-21.91) |
| waku | default | 0.59 (0.53-0.60) | 3.77 (3.51-3.81) | 4.66 (4.66-4.79) | 19.77 (19.11-19.94) | 2.60 (2.60-2.62) | 23.44 (23.43-23.45) |

## part B, runtime: cpu_per_request, median (min-max)

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro | default | 78 (77-82) | 140 (139-144) | 321 (307-351) | 303 (292-335) | 863 (855-902) | 825 (821-853) |
| next | minimal | 213 (204-219) | 804 (786-841) | 808 (795-837) | 786 (774-819) | 5277 (5098-5583) | 4739 (4594-5094) |
| next-cc | minimal | 215 (212-228) | 809 (797-840) | 34052 (32890-37739) | 815 (806-848) | 7112 (7110-7688) | 5595 (5481-5829) |
| next-pages | minimal | 128 (125-133) | 397 (389-401) | 396 (390-404) | 384 (381-400) | 1085 (1075-1219) | 1041 (1028-1083) |
| putnami-web | minimal | 19 (18-19) | 31 (31-33) | 27 (27-28) | 27 (26-27) | 23 (22-23) | 293 (289-311) |
| react-floor | default | 8 (8-9) | 20 (19-21) | 20 (20-20) | 20 (20-21) | 13 (13-14) | 210 (209-215) |
| react-floor-node | default | 14 (13-14) | 77 (77-80) | 79 (78-80) | 78 (78-80) | 20 (19-20) | 316 (310-359) |
| react-router | minimal | 81 (81-87) | 5570 (5374-6043) | 6615 (6129-6709) | 6488 (6176-6780) | 1373 (1337-1465) | 1368 (1277-1423) |
| tanstack-start | default | 396 (391-408) | 3791 (3628-3862) | 3889 (3724-4027) | 3766 (3600-3880) | 798 (784-809) | 781 (768-794) |
| vike | minimal | 189 (187-194) | 345 (333-371) | 6938 (6725-7361) | 6868 (6646-7224) | 1597 (1586-1684) | 1505 (1476-1539) |
| waku | default | 149 (146-164) | 559 (553-639) | 27213 (26676-31286) | 25381 (24617-30617) | 3539 (3515-3741) | 3201 (3178-3526) |

## part B, runtime: peak_rps, median (min-max)

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro | default | 12837 (12265-13002) | 7162 (6953-7187) | 3111 (2851-3257) | 3302 (2983-3422) | 1039 (992-1043) | 1065 (1036-1093) |
| next | minimal | 4704 (4578-4915) | 1244 (1189-1273) | 1238 (1195-1259) | 1273 (1222-1292) | 190 (179-196) | 211 (196-218) |
| next-cc | minimal | 4642 (4395-4707) | 1236 (1191-1254) | 30 (27-31) | 1227 (1180-1238) | 141 (130-141) | 179 (172-183) |
| next-pages | minimal | 7842 (7513-8030) | 2518 (2494-2570) | 2527 (2477-2561) | 2606 (2504-2622) | 921 (820-930) | 960 (923-972) |
| putnami-web | minimal | 53403 (51905-54513) | 32046 (30483-32174) | 36656 (36108-36773) | 37645 (36891-37989) | 44333 (43129-44730) | 2657 (2539-2670) |
| react-floor | default | 117589 (116036-118247) | 49437 (48468-51558) | 49866 (49294-50283) | 50052 (47692-50456) | 75596 (70477-79135) | 2883 (2868-2897) |
| react-floor-node | default | 72689 (71325-76046) | 12918 (12440-12926) | 12608 (12434-12765) | 12788 (12514-12847) | 51017 (50372-52093) | 2177 (2093-2202) |
| react-router | minimal | 12276 (11508-12345) | 179 (165-186) | 151 (148-163) | 154 (147-162) | 685 (639-708) | 679 (671-748) |
| tanstack-start | default | 2524 (2450-2560) | 264 (259-276) | 257 (248-269) | 265 (258-278) | 1247 (1229-1264) | 1271 (1255-1288) |
| vike | minimal | 5285 (5144-5338) | 2897 (2697-3005) | 144 (136-149) | 146 (139-150) | 626 (594-631) | 664 (649-677) |
| waku | default | 6725 (6104-6852) | 1788 (1565-1808) | 37 (32-38) | 40 (33-41) | 283 (267-285) | 313 (283-315) |

## part B, runtime: memory_under_load, median (min-max)

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro | default | 61 (60-62) | 107 (106-108) | 141 (141-141) | 142 (141-148) | 125 (114-130) | 122 (119-133) |
| next | minimal | 101 (99-102) | 124 (118-127) | 134 (122-137) | 134 (124-140) | 169 (162-171) | 174 (166-177) |
| next-cc | minimal | 101 (101-103) | 125 (120-128) | 237 (223-317) | 210 (202-275) | 216 (207-282) | 220 (214-289) |
| next-pages | minimal | 88 (87-90) | 114 (108-118) | 117 (110-119) | 116 (113-117) | 140 (134-142) | 142 (141-146) |
| putnami-web | minimal | 25 (24-25) | 22 (21-22) | 35 (31-38) | 24 (23-24) | 70 (69-72) | 106 (104-109) |
| react-floor | default | 22 (20-22) | 15 (14-15) | 28 (27-29) | 19 (18-19) | 33 (32-33) | 53 (52-54) |
| react-floor-node | default | 39 (38-39) | 59 (56-59) | 61 (59-63) | 61 (58-65) | 70 (68-71) | 93 (91-94) |
| react-router | minimal | 63 (63-63) | 114 (111-117) | 119 (116-128) | 132 (119-137) | 130 (122-133) | 130 (122-133) |
| tanstack-start | default | 99 (98-100) | 110 (109-123) | 121 (111-130) | 119 (113-127) | 118 (116-124) | 119 (117-125) |
| vike | minimal | 76 (76-81) | 117 (116-121) | 133 (122-138) | 132 (123-135) | 135 (124-136) | 134 (124-137) |
| waku | default | 80 (80-81) | 149 (148-149) | 201 (200-212) | 208 (207-219) | 176 (171-185) | 179 (174-188) |

## part B, fixed-rate: latency_p50 ms

| subject | profile | /static |
|---|---|---|
| astro | default | 0.53 (0.52-0.54) |
| next | minimal | 1.17 (1.16-1.17) |
| next-cc | minimal | 1.17 (1.15-1.19) |
| next-pages | minimal | 0.81 (0.80-0.81) |
| putnami-web | minimal | 0.32 (0.31-0.32) |
| react-floor | default | 0.26 (0.26-0.27) |
| react-floor-node | default | 0.36 (0.35-0.36) |
| react-router | minimal | 27.87 (27.87-28.32) |
| tanstack-start | default | 24.52 (24.42-24.63) |
| vike | minimal | 0.75 (0.73-0.76) |
| waku | default | 0.93 (0.91-0.93) |

## part B, fixed-rate: latency_p99 ms

| subject | profile | /static |
|---|---|---|
| astro | default | 3.40 (1.73-4.39) |
| next | minimal | 3.86 (3.84-4.10) |
| next-cc | minimal | 3.99 (3.84-4.20) |
| next-pages | minimal | 3.74 (3.52-3.84) |
| putnami-web | minimal | 0.55 (0.51-0.58) |
| react-floor | default | 0.49 (0.47-0.51) |
| react-floor-node | default | 0.60 (0.58-0.60) |
| react-router | minimal | 52.04 (51.13-56.39) |
| tanstack-start | default | 38.05 (36.15-39.08) |
| vike | minimal | 13.01 (7.97-15.59) |
| waku | default | 13.80 (12.49-14.54) |

## part B, timing: ttfb ms

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro | default | 0.38 (0.38-0.38) | 0.39 (0.38-0.40) | 0.70 (0.68-0.72) | 0.69 (0.64-0.70) | 22.23 (22.11-22.38) | 21.89 (21.85-22.04) |
| next | minimal | 0.91 (0.84-0.93) | 1.18 (1.18-1.23) | 1.15 (1.14-1.16) | 1.16 (1.13-1.17) | 6.09 (5.92-7.35) | 24.66 (24.14-24.93) |
| next-cc | minimal | 0.92 (0.88-0.98) | 1.17 (1.16-1.19) | 1.52 (1.51-1.55) | 1.13 (1.10-1.13) | 1.36 (1.30-1.37) | 1.02 (1.02-1.05) |
| next-pages | minimal | 0.56 (0.56-0.57) | 0.87 (0.86-0.88) | 0.80 (0.79-0.83) | 0.76 (0.76-0.76) | 22.13 (22.05-22.17) | 21.90 (21.87-22.07) |
| putnami-web | minimal | 0.08 (0.08-0.09) | 0.09 (0.09-0.10) | 0.08 (0.08-0.09) | 0.08 (0.08-0.08) | 0.10 (0.10-0.10) | 20.97 (20.96-21.04) |
| react-floor | default | 0.04 (0.03-0.04) | 0.07 (0.07-0.07) | 0.07 (0.07-0.07) | 0.07 (0.07-0.08) | 0.04 (0.04-0.04) | 20.60 (20.59-20.64) |
| react-floor-node | default | 0.09 (0.09-0.09) | 0.16 (0.16-0.16) | 0.16 (0.15-0.16) | 0.14 (0.14-0.14) | 0.09 (0.09-0.10) | 20.81 (20.77-20.82) |
| react-router | minimal | 0.38 (0.37-0.38) | 26.37 (26.33-26.86) | 26.11 (26.05-26.41) | 25.90 (25.86-26.07) | 21.98 (21.98-22.00) | 21.89 (21.83-21.91) |
| tanstack-start | default | 1.50 (1.37-1.51) | 24.60 (24.59-24.69) | 24.19 (24.16-24.28) | 24.09 (24.06-24.10) | 21.57 (21.48-21.61) | 21.39 (21.39-21.43) |
| vike | minimal | 0.50 (0.48-0.50) | 0.59 (0.59-0.59) | 26.42 (26.39-26.70) | 25.86 (25.74-26.22) | 22.26 (22.12-22.36) | 22.01 (21.91-22.07) |
| waku | default | 0.36 (0.36-0.37) | 0.35 (0.34-0.36) | 21.27 (20.96-24.70) | 19.77 (18.66-22.60) | 2.69 (2.69-2.90) | 24.86 (24.65-24.91) |

## part B, timing: first_content ms

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro | default | 0.38 (0.38-0.38) | 0.39 (0.38-0.40) | 0.70 (0.68-0.72) | 0.69 (0.64-0.70) | 22.23 (22.11-22.38) | 21.89 (21.85-22.04) |
| next | minimal | 0.91 (0.84-0.93) | 1.18 (1.18-1.23) | 1.15 (1.14-1.16) | 1.16 (1.13-1.17) | 6.19 (6.03-7.46) | 24.70 (24.49-25.12) |
| next-cc | minimal | 0.92 (0.88-0.98) | 1.17 (1.16-1.19) | 37.12 (36.69-37.75) | 1.13 (1.10-1.13) | 8.69 (8.06-9.20) | 26.08 (25.91-26.20) |
| next-pages | minimal | 0.56 (0.56-0.57) | 0.87 (0.86-0.88) | 0.80 (0.79-0.83) | 0.76 (0.76-0.76) | 22.13 (22.05-22.17) | 21.90 (21.87-22.07) |
| putnami-web | minimal | 0.08 (0.08-0.09) | 0.09 (0.09-0.10) | 0.08 (0.08-0.09) | 0.08 (0.08-0.08) | 0.10 (0.10-0.10) | 21.02 (20.99-21.08) |
| react-floor | default | 0.04 (0.03-0.04) | 0.07 (0.07-0.07) | 0.07 (0.07-0.07) | 0.07 (0.07-0.08) | 0.04 (0.04-0.04) | 20.60 (20.59-20.64) |
| react-floor-node | default | 0.09 (0.09-0.09) | 0.16 (0.16-0.16) | 0.16 (0.15-0.16) | 0.14 (0.14-0.14) | 0.09 (0.09-0.10) | 20.81 (20.77-20.82) |
| react-router | minimal | 0.38 (0.37-0.38) | 26.37 (26.33-26.86) | 26.11 (26.05-26.41) | 25.90 (25.86-26.07) | 21.98 (21.98-22.00) | 21.89 (21.83-21.91) |
| tanstack-start | default | 1.50 (1.37-1.51) | 24.60 (24.59-24.69) | 24.19 (24.16-24.28) | 24.09 (24.06-24.10) | 21.57 (21.48-21.61) | 21.39 (21.39-21.43) |
| vike | minimal | 0.50 (0.48-0.50) | 0.59 (0.59-0.59) | 26.42 (26.39-26.70) | 25.86 (25.74-26.22) | 22.26 (22.12-22.36) | 22.01 (21.91-22.07) |
| waku | default | 0.52 (0.52-0.53) | 0.59 (0.56-0.59) | 24.39 (23.52-28.09) | 22.82 (22.48-26.87) | 4.37 (4.19-4.40) | 26.14 (25.90-26.23) |

## part B, timing: last_byte ms

| subject | profile | / | /static | /isr | /tagged | /user/cached | /user/live |
|---|---|---|---|---|---|---|---|
| astro | default | 0.48 (0.48-0.54) | 0.49 (0.48-0.50) | 0.79 (0.78-0.81) | 0.78 (0.75-0.81) | 22.32 (22.20-22.48) | 22.12 (21.99-22.15) |
| next | minimal | 0.98 (0.92-1.00) | 1.60 (1.59-1.64) | 1.57 (1.55-1.58) | 1.57 (1.54-1.59) | 6.26 (6.09-7.52) | 24.99 (24.77-25.34) |
| next-cc | minimal | 0.99 (0.97-1.06) | 1.59 (1.57-1.61) | 37.51 (37.05-38.12) | 1.54 (1.51-1.55) | 9.02 (8.30-9.48) | 26.21 (26.11-26.32) |
| next-pages | minimal | 0.63 (0.62-0.63) | 1.03 (1.02-1.03) | 0.95 (0.94-0.99) | 0.91 (0.91-0.92) | 22.20 (22.20-22.21) | 22.04 (21.98-22.12) |
| putnami-web | minimal | 0.09 (0.09-0.10) | 0.14 (0.14-0.14) | 0.13 (0.13-0.14) | 0.13 (0.13-0.13) | 0.11 (0.11-0.11) | 21.04 (21.02-21.09) |
| react-floor | default | 0.04 (0.04-0.04) | 0.10 (0.10-0.10) | 0.10 (0.10-0.10) | 0.10 (0.10-0.11) | 0.05 (0.05-0.06) | 20.62 (20.61-20.66) |
| react-floor-node | default | 0.12 (0.11-0.12) | 0.23 (0.23-0.24) | 0.23 (0.23-0.23) | 0.22 (0.21-0.22) | 0.12 (0.12-0.13) | 20.87 (20.85-20.87) |
| react-router | minimal | 0.47 (0.47-0.48) | 26.71 (26.61-27.14) | 26.34 (26.27-26.65) | 26.13 (26.08-26.30) | 22.11 (22.05-22.16) | 21.94 (21.90-22.00) |
| tanstack-start | default | 1.57 (1.47-1.58) | 24.76 (24.74-24.85) | 24.39 (24.35-24.51) | 24.25 (24.22-24.28) | 21.64 (21.54-21.66) | 21.44 (21.44-21.52) |
| vike | minimal | 0.61 (0.59-0.61) | 0.80 (0.80-0.81) | 26.56 (26.53-26.85) | 26.01 (25.88-26.37) | 22.35 (22.23-22.50) | 22.07 (21.96-22.19) |
| waku | default | 0.62 (0.61-0.63) | 1.20 (1.14-1.22) | 25.33 (23.97-28.54) | 23.24 (23.13-27.54) | 4.45 (4.27-4.47) | 26.20 (25.97-26.27) |

## part A, from React to the defaults: runtime cpu_per_request µs, median (min-max)

| subject | step | / | /table/1000 |
|---|---|---|---|
| next | react-floor-node default | 44 (43-45) | 2273 (2238-2421) |
| next | next minimal | 1733 (1694-1874) | 27174 (25353-27372) |
| next | next default | 1807 (1783-1855) | 27154 (26130-28003) |
| next-pages | react-floor-node default | 44 (43-45) | 2273 (2238-2421) |
| next-pages | next-pages minimal | 668 (657-715) | 4410 (4379-4496) |
| next-pages | next-pages default | 731 (727-752) | 4905 (4836-5014) |
| putnami-web | react-floor default | 28 (28-29) | 1945 (1922-2018) |
| putnami-web | putnami-web bare | 53 (50-53) | 1944 (1937-2013) |
| putnami-web | putnami-web minimal | 51 (51-53) | 1915 (1905-1962) |
| putnami-web | putnami-web default | 72 (70-74) | 2014 (2007-2087) |
| react-router | react-floor-node default | 44 (43-45) | 2273 (2238-2421) |
| react-router | react-router minimal | 606 (602-631) | 6110 (6048-6390) |
| react-router | react-router default | 719 (711-752) | 6311 (6232-6614) |
| vike | react-floor-node default | 44 (43-45) | 2273 (2238-2421) |
| vike | vike minimal | 657 (638-777) | 5012 (4996-8320) |
| vike | vike default | 646 (642-668) | 5669 (5501-5780) |

## part A, price of the defaults: runtime cpu_per_request µs, difference of the medians

| subject | profiles | / | /table/1000 |
|---|---|---|---|
| next | default − minimal | +74 | -20 |
| next-pages | default − minimal | +63 | +495 |
| putnami-web | default − minimal | +21 | +99 |
| putnami-web | minimal − bare | -1 | -29 |
| react-router | default − minimal | +113 | +201 |
| vike | default − minimal | -11 | +656 |

## part B, from React to the defaults: runtime cpu_per_request µs, median (min-max)

| subject | step | /static | /user/live |
|---|---|---|---|
| next | react-floor-node default | 77 (77-80) | 316 (310-359) |
| next | next minimal | 804 (786-841) | 4739 (4594-5094) |
| next | next default | 1483 (1472-1532) | 4890 (4807-5153) |
| next-cc | react-floor-node default | 77 (77-80) | 316 (310-359) |
| next-cc | next-cc minimal | 809 (797-840) | 5595 (5481-5829) |
| next-cc | next-cc default | 1498 (1479-1513) | 5694 (5619-6067) |
| next-pages | react-floor-node default | 77 (77-80) | 316 (310-359) |
| next-pages | next-pages minimal | 397 (389-401) | 1041 (1028-1083) |
| next-pages | next-pages default | 704 (696-714) | 1192 (1170-1293) |
| putnami-web | react-floor default | 20 (19-21) | 210 (209-215) |
| putnami-web | putnami-web bare | 31 (30-31) | 312 (310-322) |
| putnami-web | putnami-web minimal | 31 (31-33) | 293 (289-311) |
| putnami-web | putnami-web default | 40 (39-41) | 355 (352-372) |
| react-router | react-floor-node default | 77 (77-80) | 316 (310-359) |
| react-router | react-router minimal | 5570 (5374-6043) | 1368 (1277-1423) |
| react-router | react-router default | 5552 (5532-5737) | 1474 (1452-1563) |
| vike | react-floor-node default | 77 (77-80) | 316 (310-359) |
| vike | vike minimal | 345 (333-371) | 1505 (1476-1539) |
| vike | vike default | 353 (344-362) | 1652 (1596-1764) |

## part B, price of the defaults: runtime cpu_per_request µs, difference of the medians

| subject | profiles | /static | /user/live |
|---|---|---|---|
| next | default − minimal | +679 | +151 |
| next-cc | default − minimal | +689 | +100 |
| next-pages | default − minimal | +306 | +151 |
| putnami-web | default − minimal | +9 | +62 |
| putnami-web | minimal − bare | +0 | -19 |
| react-router | default − minimal | -18 | +107 |
| vike | default − minimal | +8 | +147 |

## browser, median of the rounds

Compare the pages of one class at a time (web/SPEC.md, "Page classes").

| class | page | subject | profile | lcp ms | tbt ms | html KiB gzip | js KiB gzip | hydrated |
|---|---|---|---|---|---|---|---|---|
| per request | render:/ | astro | default | 40 (40-44) | 0 (0-0) | 0.4 (0.4-0.4) | 0.0 (0.0-0.0) | - |
| per request | render:/ | next | minimal | 64 (60-68) | 71 (69-71) | 1.5 (1.5-1.5) | 133.5 (133.5-133.5) | - |
| per request | render:/ | next-pages | minimal | 56 (52-56) | 0 (0-45) | 0.8 (0.8-0.8) | 116.0 (116.0-116.0) | - |
| per request | render:/ | putnami-web | minimal | 48 (44-48) | 0 (0-0) | 0.5 (0.5-0.5) | 85.6 (85.6-85.6) | - |
| per request | render:/ | react-floor | default | 44 (40-48) | 0 (0-0) | 0.4 (0.4-0.4) | 65.2 (65.2-65.2) | - |
| per request | render:/ | react-floor-node | default | 48 (40-52) | 0 (0-0) | 0.4 (0.4-0.4) | 65.2 (65.2-65.2) | - |
| per request | render:/ | react-router | minimal | 68 (60-68) | 7 (6-7) | 1.9 (1.9-1.9) | 112.7 (112.7-112.7) | - |
| per request | render:/ | tanstack-start | default | 52 (48-52) | 0 (0-0) | 0.9 (0.9-0.9) | 107.2 (107.2-107.2) | - |
| per request | render:/ | vike | minimal | 56 (52-56) | 15 (14-15) | 0.6 (0.6-0.6) | 92.3 (92.3-92.3) | - |
| per request | render:/ | waku | default | 48 (48-56) | 0 (0-0) | 1.8 (1.8-1.8) | 85.3 (85.3-85.3) | - |
| per request | render:/table/100 | astro | default | 56 (56-56) | 0 (0-0) | 1.1 (1.1-1.1) | 0.0 (0.0-0.0) | - |
| per request | render:/table/100 | next | minimal | 76 (72-80) | 72 (0-72) | 4.1 (4.1-4.1) | 133.5 (133.5-133.5) | - |
| per request | render:/table/100 | next-pages | minimal | 68 (64-80) | 0 (0-0) | 2.4 (2.4-2.4) | 116.1 (116.1-116.1) | - |
| per request | render:/table/100 | putnami-web | minimal | 60 (56-64) | 0 (0-0) | 2.1 (2.1-2.1) | 85.7 (85.7-85.7) | - |
| per request | render:/table/100 | react-floor | default | 56 (56-60) | 0 (0-0) | 1.9 (1.9-1.9) | 65.2 (65.2-65.2) | - |
| per request | render:/table/100 | react-floor-node | default | 56 (52-56) | 0 (0-0) | 1.9 (1.9-1.9) | 65.2 (65.2-65.2) | - |
| per request | render:/table/100 | react-router | minimal | 76 (76-80) | 8 (7-8) | 4.6 (4.6-4.6) | 112.8 (112.8-112.8) | - |
| per request | render:/table/100 | tanstack-start | default | 64 (60-68) | 0 (0-0) | 2.7 (2.7-2.7) | 107.3 (107.3-107.3) | - |
| per request | render:/table/100 | vike | minimal | 64 (64-68) | 15 (14-16) | 2.2 (2.2-2.2) | 92.4 (92.4-92.4) | - |
| per request | render:/table/100 | waku | default | 68 (68-68) | 0 (0-0) | 4.5 (4.5-4.5) | 85.3 (85.3-85.3) | - |
| document | cache:/ | astro | default | 40 (40-40) | 0 (0-0) | 0.3 (0.3-0.3) | 0.0 (0.0-0.0) | - |
| document | cache:/ | next | minimal | 56 (56-60) | 70 (69-72) | 1.5 (1.5-1.5) | 133.5 (133.5-133.5) | - |
| document | cache:/ | next-cc | minimal | 60 (52-68) | 75 (74-75) | 1.5 (1.5-1.5) | 133.9 (133.9-133.9) | - |
| document | cache:/ | next-pages | minimal | 52 (48-56) | 0 (0-0) | 0.8 (0.8-0.8) | 116.1 (116.1-116.1) | - |
| document | cache:/ | putnami-web | minimal | 40 (40-40) | 0 (0-0) | 0.3 (0.3-0.3) | 0.0 (0.0-0.0) | - |
| document | cache:/ | react-floor | default | 40 (40-40) | 0 (0-0) | 0.3 (0.3-0.3) | 0.0 (0.0-0.0) | - |
| document | cache:/ | react-floor-node | default | 40 (40-40) | 0 (0-0) | 0.3 (0.3-0.3) | 0.0 (0.0-0.0) | - |
| document | cache:/ | react-router | minimal | 64 (60-64) | 7 (6-8) | 1.9 (1.9-1.9) | 111.9 (111.9-111.9) | - |
| document | cache:/ | tanstack-start | default | 48 (48-52) | 23 (0-26) | 0.9 (0.9-0.9) | 108.9 (108.9-108.9) | - |
| document | cache:/ | vike | minimal | 52 (48-52) | 14 (14-15) | 0.6 (0.6-0.6) | 92.4 (92.4-92.4) | - |
| document | cache:/ | waku | default | 48 (44-48) | 0 (0-0) | 1.8 (1.8-1.8) | 85.3 (85.3-85.3) | - |
| interactive | cache:/static | astro | default | 168 (164-168) | 3 (3-4) | 10.2 (10.2-10.2) | 67.5 (67.5-67.5) | yes |
| interactive | cache:/static | next | minimal | 180 (176-180) | 79 (79-80) | 28.6 (28.6-28.6) | 133.8 (133.8-133.8) | yes |
| interactive | cache:/static | next-cc | minimal | 180 (172-180) | 83 (82-85) | 28.6 (28.6-28.6) | 134.2 (134.2-134.2) | yes |
| interactive | cache:/static | next-pages | minimal | 172 (168-176) | 4 (2-11) | 16.3 (16.3-16.4) | 116.3 (116.3-116.3) | yes |
| interactive | cache:/static | putnami-web | minimal | 156 (156-164) | 0 (0-0) | 7.7 (7.7-7.7) | 74.9 (74.9-74.9) | yes |
| interactive | cache:/static | react-floor | default | 156 (152-156) | 0 (0-0) | 7.5 (7.5-7.5) | 64.3 (64.3-64.3) | yes |
| interactive | cache:/static | react-floor-node | default | 156 (152-160) | 0 (0-0) | 7.5 (7.5-7.5) | 64.3 (64.3-64.3) | yes |
| interactive | cache:/static | react-router | minimal | 208 (208-216) | 7 (7-8) | 27.3 (27.3-27.3) | 112.3 (112.3-112.3) | yes |
| interactive | cache:/static | tanstack-start | default | 204 (196-204) | 0 (0-26) | 19.4 (19.4-19.4) | 109.2 (109.2-109.2) | yes |
| interactive | cache:/static | vike | minimal | 168 (168-172) | 16 (16-17) | 16.2 (16.2-16.2) | 92.8 (92.8-92.8) | yes |
| interactive | cache:/static | waku | default | 180 (172-184) | 0 (0-3) | 28.8 (28.8-28.8) | 85.6 (85.6-85.6) | yes |
| interactive | cache:/user/cached | astro | default | 92 (92-96) | 8 (0-9) | 3.4 (3.4-3.4) | 67.5 (67.5-67.5) | yes |
| interactive | cache:/user/cached | next | minimal | 92 (84-92) | 72 (0-74) | 4.2 (4.2-4.2) | 133.8 (133.8-133.8) | yes |
| interactive | cache:/user/cached | next-cc | minimal | 92 (76-92) | 73 (59-73) | 4.8 (4.8-4.8) | 134.2 (134.2-134.2) | yes |
| interactive | cache:/user/cached | next-pages | minimal | 92 (92-100) | 0 (0-0) | 2.5 (2.5-2.5) | 116.3 (116.3-116.3) | yes |
| interactive | cache:/user/cached | putnami-web | minimal | 64 (64-64) | 0 (0-0) | 2.2 (2.2-2.2) | 86.6 (86.6-86.6) | yes |
| interactive | cache:/user/cached | react-floor | default | 60 (56-60) | 0 (0-0) | 1.2 (1.2-1.2) | 64.3 (64.3-64.3) | yes |
| interactive | cache:/user/cached | react-floor-node | default | 56 (56-64) | 0 (0-0) | 1.2 (1.2-1.2) | 64.3 (64.3-64.3) | yes |
| interactive | cache:/user/cached | react-router | minimal | 108 (108-112) | 7 (6-8) | 4.8 (4.8-4.8) | 112.5 (112.5-112.5) | yes |
| interactive | cache:/user/cached | tanstack-start | default | 88 (84-92) | 0 (0-4) | 2.9 (2.9-2.9) | 109.2 (109.2-109.2) | yes |
| interactive | cache:/user/cached | vike | minimal | 88 (88-108) | 15 (14-16) | 2.3 (2.3-2.3) | 92.8 (92.8-92.8) | yes |
| interactive | cache:/user/cached | waku | default | 80 (76-80) | 0 (0-0) | 4.6 (4.5-4.6) | 85.6 (85.6-85.6) | yes |

## cache-behavior, last round

Publication: the rebuild is paid by the `POST`, the first `GET` or the background; the `POST` is timed, never compared; rebuild CPU includes the `POST`; 64 readers: rebuild equivalents, about 1 for one rebuild, up to 64 for one per reader (web/SPEC.md, "Publication").

| subject | profile | wrong user | isr age p50 ms | headers of /user/cached | rebuilt by | post ms | first get ms | rebuild CPU µs | 64 readers: rebuild equivalents | 64 readers: p50 / max ms |
|---|---|---|---|---|---|---|---|---|---|---|
| astro | default | 0 | 2474.48 | `` | first-get | 1.28 | 23.62 | 3752 | 45.23 | 113.13 / 266.44 |
| next | default | 0 | 2697.3 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 3.07 | 97.33 | 80930 | 1.12 | 196.47 / 239.58 |
| next | minimal | 0 | 2717.48 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 2.97 | 102.62 | 90602 | 0.81 | 142.18 / 182.39 |
| next-cc | default | 0 | 2466.78 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 3.57 | 182.58 | 158992 | 1.06 | 265.95 / 308.58 |
| next-cc | minimal | 0 | 2491.58 | `private, no-cache, no-store, max-age=0, must-revalidate` | first-get | 2.66 | 173.66 | 153725 | 0.98 | 202.04 / 218.73 |
| next-pages | default | 0 | 2503.59 | `private, no-cache, no-store, max-age=0, must-revalidate` | post | 33.8 | 1.45 | 12690 | 1.82 | 41.18 / 130.76 |
| next-pages | minimal | 0 | 2528.39 | `private, no-cache, no-store, max-age=0, must-revalidate` | post | 31.98 | 1.14 | 10836 | 1.67 | 27.62 / 101.36 |
| putnami-web | bare | 0 | 2415.0 | `private, no-cache` | first-get | 0.85 | 23.42 | 3670 | 2.99 | 31.19 / 40.99 |
| putnami-web | default | 0 | 2422.74 | `private, no-cache` | first-get | 1.01 | 23.65 | 4425 | 2.62 | 35.75 / 44.21 |
| putnami-web | minimal | 0 | 2414.27 | `private, no-cache` | first-get | 0.68 | 23.34 | 3920 | 2.38 | 30.79 / 38.95 |
| react-floor | default | 0 | 2465.21 | `` | first-get | 0.61 | 22.4 | 2355 | 2.51 | 29.37 / 35.79 |
| react-floor-node | default | 0 | 2426.21 | `` | first-get | 0.61 | 22.59 | 2203 | 0.43 | 30.39 / 39.31 |
| react-router | default | 0 | 26.64 | `private, max-age=60` | first-get | 1.45 | 26.72 | 1122 | 6.51 | 365.33 / 424.6 |
| react-router | minimal | 0 | 26.45 | `private, max-age=60` | first-get | 1.14 | 26.21 | 1808 | 8.51 | 353.16 / 426.84 |
| tanstack-start | default | 0 | 24.67 | `private, max-age=60` | first-get | 0.91 | 24.13 | 673 | 13.74 | 143.47 / 304.02 |
| vike | default | 0 | 25.72 | `no-store, max-age=0` | first-get | 1.19 | 26.34 | 2283 | 4.55 | 241.3 / 520.69 |
| vike | minimal | 0 | 25.72 | `no-store, max-age=0` | first-get | 1.02 | 26.11 | 1703 | -8.59 | 233.21 / 508.72 |
| waku | default | 0 | 2520.42 | `` | first-get | 0.98 | 49.0 | 8277 | 37.03 | 1054.42 / 1670.25 |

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
| astro | default | 179.3 (177.9-181.2) | 202.5 (200.2-204.1) | 23.2 (22.6-23.7) | 30.8 (30.7-31.0) |
| next | minimal | 430.2 (429.1-436.8) | 514.3 (508.5-518.8) | 82.7 (78.5-85.8) | 49.1 (49.0-49.2) |
| next-cc | minimal | 455.3 (453.1-463.9) | 506.0 (501.9-517.2) | 50.1 (48.2-53.4) | 49.0 (48.7-49.1) |
| next-pages | minimal | 391.8 (390.2-394.9) | 418.0 (415.5-421.7) | 26.5 (25.7-27.0) | 42.4 (42.2-42.5) |
| putnami-web | minimal | 25.8 (25.2-26.4) | 31.2 (30.9-32.1) | 5.5 (5.3-5.8) | 14.3 (14.1-14.5) |
| react-floor | default | 44.7 (43.7-45.4) | 51.0 (50.0-51.7) | 6.3 (6.3-6.3) | 10.2 (10.2-10.4) |
| react-floor-node | default | 90.3 (89.9-93.0) | 100.9 (100.9-104.1) | 11.0 (10.7-11.1) | 21.3 (21.1-21.5) |
| react-router | minimal | 233.8 (232.6-238.2) | 274.4 (273.4-281.5) | 41.1 (40.1-43.0) | 34.5 (34.4-34.8) |
| tanstack-start | default | 121.4 (117.8-122.1) | 149.7 (145.8-150.1) | 27.9 (27.9-28.2) | 25.5 (25.4-25.5) |
| vike | minimal | 260.4 (258.8-262.9) | 320.9 (318.1-324.4) | 60.9 (59.8-61.6) | 48.7 (48.6-48.8) |
| waku | default | 109.0 (107.2-110.3) | 160.9 (158.2-164.1) | 51.1 (50.8-53.4) | 26.8 (26.7-27.0) |

## invalid passes: 0


## pass durations

| kind | passes | median s | total s |
|---|---|---|---|
| setup | 5 | 34 | 171 |
| isolation | 5 | 11 | 54 |
| build | 55 | 19 | 1176 |
| aa | 5 | 271 | 1353 |
| runtime | 180 | 160 | 20947 |
| cache-behavior | 40 | 65 | 2627 |
| timing | 63 | 6 | 476 |
| fixed-rate | 63 | 28 | 2535 |
| browser | 33 | 98 | 3106 |
| startup | 55 | 27 | 1458 |

Total: 565.0 min
