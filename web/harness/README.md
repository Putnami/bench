# web harness

The scripts that measure the `web` category, as [METHOD.md](../../METHOD.md) and [web/SPEC.md](../SPEC.md) define it. They run on any Linux machine with Docker and cgroup v2 (or cgroup v1, for development: `tools/cgroup.py`), and on macOS with Docker Desktop. Only the reference machine ([machines/gcp-c4.md](../../machines/gcp-c4.md)) produces published numbers.

## Run

```bash
web/harness/campaign.sh                                                # the rounds of web/SPEC.md, "Scenarios"
SUBJECTS="putnami-web react-floor" web/harness/campaign.sh --rounds 2    # some subjects, 2 rounds
CELLS="putnami-web/minimal react-floor/default" web/harness/campaign.sh  # parity on every profile, measures of these cells only
web/harness/campaign.sh --rounds-of "runtime=5 browser=1"              # a scenario runs in rounds 1 to n; one not listed, in none
web/harness/campaign.sh --runtime bun                                  # every subject on Bun (METHOD.md, section 2)
```

Output goes to `$BENCH_OUT` (default `out/local`): `results.csv`, `summary.md`, `manifest.json`, `invalid.csv`, `passes.csv`, `parity/` and `raw/`.

## Subjects, parts and profiles

| Name | Meaning |
|---|---|
| Part A, `render` | `web/subjects/<subject>/render/`: the pages of part A, every cache off |
| Part B, `cache` | `web/subjects/<subject>/cache/`: the pages of part B, on the framework's cache |
| Part C, browser | Chromium loads `/` and `/table/100` of part A's image, and `/`, `/static` and `/user/cached` of part B's ([web/SPEC.md](../SPEC.md), "Page classes") |
| Image | `web-<subject>-<part>`, built on the machine by `build.sh` |
| `react-floor-node` | The sources of `react-floor`, the `node` target of its Dockerfile: the same pages on Node.js, with `node:http` and `renderToPipeableStream`. The floor of the subjects on Node.js; `react-floor` is the `bun` target |
| Profile | `default` for every subject. In a subject's folder, `profiles/<profile>.env` adds one, passed with `docker run --env-file`; `profiles/<profile>.build` adds one with its own image, built with those `docker build` options and tagged `web-<subject>-<part>-<profile>` |
| Compared profile | `minimal` when the subject has one, else `default` (`lib.sh` `compared_of`): its side of the floor pair. It runs every scenario on every page; the other profiles run `runtime` on the representative pages, and `cache-behavior` once ([web/SPEC.md](../SPEC.md), "Scenarios") |

## Scripts

| Script | Does |
|---|---|
| `campaign.sh` | Everything below, in order: machine record, setup, isolation check, builds, parity, A/A, the rounds, then the results. The order of the subjects rotates each round. A failed pass is recorded and the campaign goes on. `--first-round K` runs from round K, in its order; `--rounds-of` sets the rounds of each scenario; `--rates` gives another rates file; `--runtime bun` runs every subject on Bun, the Bun variant of each subject on Node.js |
| `reference.sh <project> <zone> <campaign-dir> [rounds] [-- <campaign.sh options>]` | The campaign on several VMs, from a workstation: one VM per round, every scenario, then the merge and the results ([METHOD.md](../../METHOD.md), section 5). `-- --runtime bun` runs it on Bun |
| `merge.py <campaign-dir>` | Merges the VMs' outputs under `<campaign-dir>/vms/` into one campaign. Refuses a VM that did not exit 0 or failed its A/A test, two VMs with different definitions or fixed rates, and a raw file from two VMs |
| `setup.sh`, `teardown.sh` | The Docker network, the tools image and the Chromium image |
| `build.sh [subjects]` | Builds each subject's images, and records each image's versions and runtime, read in the image. It first removes the image of an earlier build, and `campaign.sh` does not measure a subject whose build fails. `putnami-web` builds with the `putnami` CLI its workspace pins (`putnami pin`, in `putnami.lock.json`), without the putnami cache |
| `parity.sh [subjects]` | The spec's parity check of every part and profile. A subject that fails is not measured. It also records each page's headers and security headers, its compression, the status of `HEAD /` and `OPTIONS /`, and the log lines per request (report only) |
| `runtime.sh <subject> <profile> <part> <pinned\|quota> <round>` | One runtime pass: each page, warm-up then measure, with wrk; in part B, with the count of `fetchRows` calls, and the variants of a page the subject has (`variants_of` in `lib.sh`) after the spec's pages |
| `fixedrate.sh <subject> <profile> <part> <round>` | One fixed-rate pass: each page of `rates.json` at its rate, with oha |
| `rates.json`, `rates-bun.json` | The fixed rates of the current campaign, by the rule of [web/SPEC.md](../SPEC.md), "Scenarios": `{"<part>:<path>": requests per second}`. `rates.json` for a campaign on first runtimes, the default; `rates-bun.json` for a campaign on Bun, passed with `--rates` |
| `rates.py <out>` | Computes rates from a campaign's runtime passes: for each page, half the slowest subject's median `peak_rps` (runtime, pinned). Its output is what `rates.json` gets before a campaign |
| `timing.sh <subject> <profile> <part> <round>` | Unloaded timing: 20 requests to warm up, then 50, one client |
| `browser.sh <subject> <profile> <round>` | Part C in Chromium |
| `cache.sh <subject> <profile> <round>` | The cache-behavior checks of part B, then the hydration check in Chromium |
| `startup.sh <subject> <profile> <round> <starts>` | Start-to-ready and first-page times, idle memory, on part A's image (part B's for a subject without part A) |
| `aa.sh [passes]` | The A/A test of the machine: `react-floor`, profile `default`, page `/` of part A, each pass on a fresh container; `aa.csv`, `aa.json` and `raw-aa/` |
| `isolation.sh` | Shows how the scheduler spreads four busy threads over the service cores, with and without `--cpus=1` |
| `machine.sh` | `machine.txt` and `machine.json`: CPU model, kernel and its command line, isolated and tickless cores, Docker, zone |
| `results.py <out>` | `results.csv` in the long format (valid passes only), `summary.md`, `manifest.json`; with `vms.json` (merge.py), each VM and its A/A test |

`tools/` is the image that holds wrk, oha, the Lua scripts and the Python probes. It runs pinned to the generator or probe cores and reads the host's cgroups, mounted at `/host/cgroup`. `browser/` is Playwright's Chromium image with `browser.cjs`.

## Cores

The layout follows the CPU count of the Docker host: 16 or more, the reference layout; 10 to 15, the workstation layout. Each variable overrides its layout; a host with fewer than 10 CPUs must set all four.

| Use | Variable | Reference (16 cores) | Workstation (10 CPUs) |
|---|---|---|---|
| System, Docker, harness | | 0-1 | 0-1 |
| Service, `pinned` condition, and every scenario but `runtime-quota` | `SVC_CPU` | 2 | 2 |
| Service, `quota` condition (`--cpus=1`) | `SVC_CPUS` | 2-5 | 2-5 |
| wrk `-c64`, one thread per core, oha | `GEN_CPUS` | 6-9 | 6-7 |
| Probes, start-up poller, Chromium | `PROBE_CPUS` | 14-15 | 8-9 |

`WARMUP_S`, `MEASURE_S` and `RATE_S` set shorter windows; `LOADS` (or `--loads`) fewer browser loads. Numbers from a machine other than the reference are for developing the harness only.

## Docker Desktop

On macOS, the Docker host is Docker Desktop's Linux VM: the core numbers are its virtual CPUs, and the cgroups and `/proc/stat` the harness reads are its own, read from inside the tools image. A run there checks that every subject builds, starts, answers and is measured. Its numbers, start-up times included, are not results.

```bash
BENCH_OUT=out/smoke WARMUP_S=2 MEASURE_S=5 RATE_S=5 web/harness/campaign.sh --rounds 1 --starts 2 --aa 0 --loads 2
```

## Pinned versions

A campaign's definition ([METHOD.md](../../METHOD.md), section 5) holds its load generators, its browser and its system. Each is pinned, so every VM of a campaign, and a later run of the same commit, gets the same ones. A pin that moves starts a new campaign.

| Item | Pin | Where |
|---|---|---|
| Tools image base | `python:3.12.13-alpine3.22`, by digest: Python 3.12.13 on Alpine 3.22 | `tools/Dockerfile` |
| wrk | `wrk=4.2.0-r2`, `luajit=2.1_p20240815-r1`, Alpine 3.22 packages. An Alpine mirror keeps the newest build of a package only: if one is replaced, the build fails | `tools/Dockerfile` |
| oha | 1.17.0, the static binary of its GitHub release for the build's architecture, checked by SHA-256 | `tools/Dockerfile` |
| Browser image | `mcr.microsoft.com/playwright:v1.65.2-noble`, by digest, with Playwright 1.65.2 from `package-lock.json` | `browser/Dockerfile` |
| Subject runtimes | `node:24.24.0-alpine` and `oven/bun:1.4.5-alpine`, by digest; putnami-web's Bun and CLI from its `putnami.lock.json` | each subject's `Dockerfile` |
| System image | `ubuntu-2404-noble-amd64-v20261210` | [machines/gcp/create.sh](../../machines/gcp/create.sh) |
| Docker | `docker.io` 29.1.3, `docker-buildx`, `containerd` and `runc`, exact Ubuntu package versions | [machines/gcp/tune.sh](../../machines/gcp/tune.sh) |

## Fixed rates

`rates.json` holds the rates of the `fixed-rate` scenario. They are set once per campaign, on the reference machine, before its rounds, and every VM of the campaign runs at them ([METHOD.md](../../METHOD.md), section 5; `merge.py` refuses two VMs with different rates):

1. On one reference VM, run the `runtime` scenario of every subject, one round: `campaign.sh --rounds 1 --scenarios runtime --aa 0`, with `--runtime bun` for a campaign on Bun.
2. `rates.py <out>` writes `rates-computed.json`: for each page, half the lowest median `peak_rps` of every cell (subject and profile) on that page. `rates-from.json` names that cell.
3. Copy the pages `fixed-rate` runs (`render:/`, `render:/table/1000`, `cache:/static`) to `rates.json`, or pass the file with `--rates`, and run the campaign at a committed state.

A machine other than the reference never sets rates.

## Measures

- **Clients**: wrk, oha, the probes and Chromium send the same browser `User-Agent`. Bot detection (isbot in React Router and TanStack Start, react-streaming in Vike) answers a crawler, or a request without one, with a buffered document. No client sends `Accept-Encoding` but Chromium.
- **CPU per request**: the service's cgroup `cpu.stat` `usage_usec`, read before and after the measured window, divided by the answers with the expected status.
- **Memory under load**: the cgroup's `memory.peak` over the window, reset through its file descriptor before it opens. Where the kernel has no reset, the harness samples `memory.current` every 100 ms; `memory_method` records which.
- **Validity**: one unexpected status, one socket error or one wrong body (checked on one answer in 100) invalidates the pass. So does a generator above 80 %: the CPU of the wrk container over the window, divided by the window times its threads (one per generator core: 4 on the reference layout). The body check holds one text node of each page, since React separates adjacent text nodes with `<!-- -->`.
- **A/A gap**: |median(A) - median(B)| / median of the CPU per request, between the A and the B passes of the A/A test. It is the gate: at most 3 %.
- **A/A spread**: (max - min) / median of the CPU per request over the A/A passes. It is reported, not a gate.
- **Part B under load**: one request alone, then the 5 s warm-up, fill the cache, so the measured window is cache hits. Without the request alone, 64 misses at once on one CPU can outlast the warm-up. The user pages go through 1,000 users in turn (`tools/users.lua`, cookie `uid`): `measure.py` first requests each user's page once, 16 at a time, since the warm-up alone does not reach every user on a slow page, and wrk's threads interleave (thread k of T sends users k, k + T, k + 2T...). `user-one` loads `/user/cached` for user 1 alone, the control of the page under 1,000 users. The page's cache keeps a user 60 s: the pass records `prime_to_window_end_s`, from the first request to the end of the window.
- **Calls of `fetchRows`**: in part B, `runtime.sh` mounts the Engine's socket (`DOCKER_SOCK`, default `/var/run/docker.sock`) in the tools container. Before and after the window, `measure.py` sends `SIGUSR2` to the service and reads the line `bench-fetches <calls>` its `fetchRows` prints in its log ([web/SPEC.md](../SPEC.md), part B). The first call of `fetchRows` sets the handler, so one request to `/user/live`, which calls `fetchRows`, comes before any signal; the signal goes to the container's process 1, the runtime in every subject's image. `fetches_per_request` is the difference over the window's expected answers; a pass without a count records why in `fetches_unavailable`.
- **Bytes per request**: wrk's bytes read over the window, headers included, divided by its requests. No client sends `Accept-Encoding`, so they are uncompressed.
- **Fixed rate**: a wrk warm-up, a wait until the service uses under 1 % of a CPU, then oha open loop for 20 s with 64 connections and latency correction. oha waits for the requests in flight at the end of the window (`-w`). oha keeps no body, so after the window one more request, with oha's headers, must match the page's pattern, and the window's answers must average its size within 2 %. Valid: every answer `200`, no error, 95 % of the rate reached, the answer after the window of the right shape, the window's answers of its size. oha cannot rotate a header: on the user pages it sends `uid=1`.
- **Timing**: one connection per request; `ttfb` to the end of the headers, `first_content` to the first `<h1` of the body, `last_byte` to the end.
- **Browser**: a new context per load (empty cache), CPU slowed 4 times through the DevTools protocol, no network throttling. `lcp`: the last `largest-contentful-paint` entry. `tbt`: the sum of each long task's time over 50 ms, from the first contentful paint until the network is idle plus 1 s. Bytes: the document and every script, raw and gzip at level 6 computed by the harness. `hydrated`: a click on `#counter` turns `Clicked 0` into `Clicked 1` within 5 s.
- **Cache behavior**: `tools/cache.py`: caching headers and the answer to `If-None-Match` (`304`, `200`, or no `ETag`); the CSP of a cache hit against the nonces of its HTML; isolation (50 users, 500 requests, 16 at a time); `/isr`, and each of its variants ([web/SPEC.md](../SPEC.md#variants-of-a-page)), polled every 50 ms for 21 s; the publication of [web/SPEC.md](../SPEC.md): who pays the rebuild, the first read, the rebuild CPU from the service's cgroup, and the rebuild equivalents of 64 readers at once; 30 new users, miss against hit.
- **Start-up**: time zero is Docker's `start` event; a poller on the probe cores, started first, polls `/health` every 5 ms, then requests `/`.
