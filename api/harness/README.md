# api harness

The scripts that measure the `api` category, as [METHOD.md](../../METHOD.md) and [api/SPEC.md](../SPEC.md) define it. They run on any Linux machine with Docker and cgroup v2, and on macOS with Docker Desktop; only the reference machine ([machines/gcp-c4.md](../../machines/gcp-c4.md)) produces published numbers.

## Run

```bash
api/harness/campaign.sh                                    # 5 rounds, 4 starts each, 10 A/A passes, rates.json
api/harness/campaign.sh --rounds 2 --starts 2 --aa 4 --scenarios "runtime startup features"   # a dry run
machines/gcp/remote.sh <project> <zone> out/dry-run -- api/harness/campaign.sh --rounds 2
api/harness/rates.py out/dry-run                           # the fixed rates of a runtime campaign
api/harness/reference.sh <project> <zone> out/<campaign>   # the reference campaign: one VM per round
```

`reference.sh` runs round K on VM K, all at once, each VM with its own A/A test, then `merge.py` merges them and `results.py` writes the campaign. A campaign that runs `fixed-rate` needs `rates.json` (api/SPEC.md, "Fixed rates").

Output goes to `$BENCH_OUT` (default `out/local`): `results.csv`, `summary.md`, `manifest.json`, `invalid.csv`, `passes.csv` and `raw/`.

## Scripts

| Script | Does |
|---|---|
| `campaign.sh` | Everything below, in order: machine record, setup, isolation check, builds, A/A, then the rounds. The order of the subjects rotates each round. Each scenario runs in its rounds (`--rounds-of`); `--first-round K` runs round K's order on one VM; `--cells "<subject>/<profile> ..."` runs those cells only, and builds only their subjects. A failed pass is recorded and the campaign goes on |
| `reference.sh <project> <zone> <dir> [rounds]` | The reference campaign on one VM per round (`machines/gcp/remote.sh`), then `merge.py` and `results.py` |
| `merge.py <dir>` | Merges the VMs' outputs into one campaign; refuses a VM that did not exit 0 or failed its A/A test, two VMs of different definitions or rates, and a raw file from two VMs |
| `fixedrate.sh <subject> <profile> <round>` | One fixed-rate pass: each route at its rate of `rates.json`, oha (`tools/rate.py`) |
| `rates.py <out>` | The fixed rates of a runtime campaign: half the slowest cell's `peak_rps` per route |
| `setup.sh`, `teardown.sh` | The Docker network, the tools image, PostgreSQL 17 and one database per subject |
| `build.sh [subjects]` | Builds each subject's image on the machine. putnami-ts builds with the `putnami` CLI its workspace pins (`putnami pin`, in `putnami.lock.json`), called by its path, one image per profile ([its README](../subjects/putnami-ts/README.md), "Image") |
| `runtime.sh <subject> <profile> <pinned\|quota> <round>` | One runtime pass: seed 1,000 tasks, then each route warm-up and measure |
| `startup.sh <subject> <profile> <round> <starts>` | Start-to-ready and first-request times, idle memory |
| `features.sh <subject> <profile>` | The feature probes of the spec, from raw sockets: 20 requests (request id headers, and the log lines they make), the protection probes, then a graceful stop and the collector's counts (telemetry) |
| `conformance.sh <subject> <profile>` | The suites `base` and `titles` of [conformance.py](checks/conformance.py) (api/SPEC.md, "Conformance"); exits 1 when a check fails |
| `aa.sh [passes]` | The A/A test: the same subject, route and condition, passes labelled A and B in turn; the gap between the A and B medians must be at most 3 % |
| `isolation.sh` | Shows how the scheduler spreads four busy threads over the service cores, with and without `--cpus=1` |
| `machine.sh` | `machine.txt` and `machine.json`: CPU model, kernel and its command line, isolated and tickless cores, Docker, zone |
| `results.py <out>` | `results.csv` in the long format (valid passes only), `summary.md`, `manifest.json` |

`tools/` is the image that holds wrk, oha, the Lua scripts, the probes, the OTLP collector and `psql`. It runs pinned to the generator or probe cores and reads the host's cgroups, mounted at `/host/cgroup`; the conformance checks (`checks/`) are mounted at `/checks`.

## Cores

The layout follows the CPU count of the Docker host: 16 or more, the reference layout; 10 to 15, the workstation layout. Each variable overrides its layout; a host with fewer than 10 CPUs must set all five.

| Use | Variable | Reference (16 cores) | Workstation (10 CPUs) |
|---|---|---|---|
| System, Docker, harness | | 0-1 | 0-1 |
| Service, `pinned` condition | `SVC_CPU` | 2 | 2 |
| Service, `quota` condition (`--cpus=1`) | `SVC_CPUS` | 2-5 | 2-5 |
| wrk (one thread per core, `-c64`), oha | `GEN_CPUS` | 6-9 | 6-7 |
| PostgreSQL 17 | `PG_CPUS` | 10-13 | 8 |
| Start-up and feature probes | `PROBE_CPUS` | 14-15 | 9 |

`WARMUP_S`, `MEASURE_S` and `RATE_S` set shorter windows. Numbers from a machine other than the reference are for developing the harness only.

## Collector

A profile that pushes telemetry (putnami-ts `observed`, api/SPEC.md, "Ladder") starts with `OTEL_EXPORTER_OTLP_ENDPOINT=http://10.77.42.20:4318`. Each pass starts its own collector beside the service, `api-otlp` (`tools/collector.py`), pinned to the generator cores: it answers every OTLP/HTTP push `200` and counts the pushes, bytes and items per signal. The pass writes the counts to `otlp.json` when the service stops.

## Docker Desktop

On macOS, the Docker host is Docker Desktop's Linux VM: the core numbers are its virtual CPUs, and the cgroups and `/proc/stat` the harness reads are its own, read from inside the tools image. A run there checks that every subject builds, starts, answers and is measured. Its numbers, start-up times included, are not results: the VM's virtual CPUs run on the Mac's cores among its other work, which the pinning does not reserve.

```bash
BENCH_OUT=out/smoke WARMUP_S=2 MEASURE_S=5 api/harness/campaign.sh --rounds 1 --starts 2 --aa 2 \
  --scenarios "runtime runtime-quota startup features"
```

Keep the Mac awake for the whole run. When the Mac sleeps (a closed lid, for example), the VM stops and its clock falls behind, then jumps. wrk then counts every connection as a timeout, or reports a window of minutes, and the pass is invalid.

## Measures

- **CPU per request**: the service's cgroup `cpu.stat` `usage_usec`, read before and after the measured window, divided by the answers with the expected status.
- **Memory under load**: the cgroup's `memory.peak` over the window, reset through its file descriptor before it opens. Where the kernel has no reset, the harness samples `memory.current` every 100 ms; `memory_method` records which.
- **Validity**: one unexpected status, one socket error or one wrong body shape (checked on one answer in 100) invalidates the pass. So does a generator above 80 %: the CPU of the wrk container over the window, divided by the window times its threads. wrk runs with `--timeout 30s` (`WRK_TIMEOUT_S`), the spec's request deadline: at saturation, an answer slower than wrk's default 2 s is a slow answer, kept with its latency, not a socket error.
- **Start-up**: time zero is Docker's `start` event; a poller on the probe cores, started first, polls `/health` every 5 ms. Both use the host's real-time clock.
- **Load**: per route, one request alone, then the warm-up, then a wait until the service uses under 1 % of a CPU (30 s at most), then the window. `prime` and `idle_wait_s` in each pass's JSON.
- **Fixed rate**: oha, open loop, 64 connections, latency correction, waits for the requests in flight (`-w`). Valid: every answer has the route's status, no error, 95 % of the rate reached, one answer after the window has the right shape, and the window's answers average its size within 2 % or 4 bytes. `get` draws its ids from the seeded tasks.
- **A/A**: the gap `|median(A) - median(B)| / median` of the CPU per request, at most 3 %; the spread, (max - min) / median, is reported with it.

## Pinned versions

Every tool and image a campaign runs is pinned, so the campaign's definition (METHOD.md, section 5) holds from one VM to the next. A pin moves in a commit, never on its own.

| What | Pin | Where |
|---|---|---|
| Tools image base | `alpine:3.25.0`, by digest | `tools/Dockerfile` |
| wrk, Python, psql, curl, jq | Alpine package versions (`wrk=4.2.0-r4`, `python3=3.14.11-r0`, `postgresql17-client=17.12-r1`) | `tools/Dockerfile` |
| oha | release 1.17.0, the static binary, checked against its SHA-256 | `tools/Dockerfile` |
| PostgreSQL | `postgres:17.12`, by digest | `lib.sh` `PG_IMAGE` |
| Subjects' base images | by tag and digest (`oven/bun:1.4.5`, `node:26.15.0`, distroless) | each subject's `Dockerfile` |
| Node.js subjects' packages | `package-lock.json`, installed with `npm ci` | each subject |
| putnami-ts | CLI, toolchain and packages in `putnami.lock.json`; images built by `putnami package` | its workspace |
| System image | `ubuntu-2404-noble-amd64-v20261210`, by name, not by family | `machines/gcp/create.sh` |
| Docker | `docker.io`, `docker-buildx`, `containerd`, `runc` at fixed versions | `machines/gcp/tune.sh` |

An Alpine or Ubuntu security update can remove a pinned package version from its archive: the build then fails, and the pin moves in a commit.
