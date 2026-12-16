#!/usr/bin/env bash
# Settings and helpers shared by the api harness. Every script sources this file.
set -euo pipefail
HARNESS=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
API=$(dirname "$HARNESS")
ROOT=$(dirname "$API")
OUT=${BENCH_OUT:-$ROOT/out/local}
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)

# Core layout (METHOD.md, section 3), by the CPU count of the Docker host: 16 or more, the reference
# layout; 10 to 15, the workstation layout (README, "Cores"). Each variable overrides its layout.
if [ -z "${SVC_CPU:-}" ] || [ -z "${SVC_CPUS:-}" ] || [ -z "${GEN_CPUS:-}" ] || [ -z "${PG_CPUS:-}" ] || [ -z "${PROBE_CPUS:-}" ]; then
  host_cpus=$(docker info --format '{{.NCPU}}')
  # A Docker daemon on this Linux host counts the CPUs it may run on: tune.sh keeps it on the house
  # cores (systemd CPUAffinity), so it counts 2. Its containers run on the cores of their cpuset.
  if [ "$(uname -s)" = Linux ] && [ -z "${DOCKER_HOST:-}" ] && [ "$(docker info --format '{{.OperatingSystem}}')" != "Docker Desktop" ]; then
    host_cpus=$(getconf _NPROCESSORS_ONLN)
  fi
  if [ "$host_cpus" -ge 16 ]; then layout=(2 2-5 6-9 10-13 14-15)
  elif [ "$host_cpus" -ge 10 ]; then layout=(2 2-5 6-7 8 9)
  else echo "the Docker host has $host_cpus CPUs: set SVC_CPU, SVC_CPUS, GEN_CPUS, PG_CPUS and PROBE_CPUS" >&2; exit 1
  fi
  SVC_CPU=${SVC_CPU:-${layout[0]}}       # the service at 1 CPU
  SVC_CPUS=${SVC_CPUS:-${layout[1]}}     # the four service cores (quota condition)
  GEN_CPUS=${GEN_CPUS:-${layout[2]}}     # load generator
  PG_CPUS=${PG_CPUS:-${layout[3]}}       # PostgreSQL
  PROBE_CPUS=${PROBE_CPUS:-${layout[4]}} # probes, start-up poller, seeding
fi

# cpu_count <cpuset>: the cores of a cpuset list, such as 6-9 or 6,7.
cpu_count() {
  local n=0 r
  for r in ${1//,/ }; do
    case $r in *-*) n=$((n + ${r#*-} - ${r%-*} + 1)) ;; *) n=$((n + 1)) ;; esac
  done
  echo "$n"
}

# Load (METHOD.md, section 4). wrk counts an answer slower than its timeout as an error: the timeout is
# the spec's request deadline, so a slow answer at saturation stays an answer, with its latency.
WRK_THREADS=${WRK_THREADS:-$(cpu_count "$GEN_CPUS")} # one wrk thread per generator core
WRK_CONNS=${WRK_CONNS:-64}
WRK_TIMEOUT_S=${WRK_TIMEOUT_S:-30}
WARMUP_S=${WARMUP_S:-5}
MEASURE_S=${MEASURE_S:-20}
RATE_S=${RATE_S:-20}                 # the fixed-rate window
GEN_MAX=${GEN_MAX:-0.8}              # a generator above this share of its threads' CPU invalidates the pass
SEED_TASKS=1000
ROUTES=${ROUTES:-health get list post check}

# route_of <route>: sets the route's request and expected answer (api/SPEC.md, "Scenarios"), shared by the
# runtime and fixed-rate passes: ROUTE_METHOD, ROUTE_PATH (for get, the prefix of a seeded id), ROUTE_BODY
# (a file in the tools container, or empty), ROUTE_EXPECT, ROUTE_PATTERN (a Lua pattern the body matches).
route_of() {
  ROUTE_METHOD=GET ROUTE_BODY="" ROUTE_EXPECT=200
  case $1 in
    health) ROUTE_PATH=/health ROUTE_PATTERN='"status"%s*:%s*"ok"' ;;
    get) ROUTE_PATH=/tasks/ ROUTE_PATTERN='"id"%s*:%s*"%x+%-' ;;
    list) ROUTE_PATH='/tasks?limit=20' ROUTE_PATTERN='"items"%s*:%s*%[%s*{' ;;
    post) ROUTE_METHOD=POST ROUTE_PATH=/tasks ROUTE_BODY=/w/post.json ROUTE_EXPECT=201 ROUTE_PATTERN='"id"%s*:%s*"%x+%-' ;;
    check) ROUTE_METHOD=POST ROUTE_PATH=/tasks/check ROUTE_BODY=/fixtures/check-1000.json ROUTE_PATTERN='"accepted"%s*:%s*900[^%d]' ;;
    *) echo "unknown route $1" >&2; return 1 ;;
  esac
}

# route_wrk <route> <ids file in the tools container>: sets WRK_ARGS, wrk's script and arguments for the route.
route_wrk() {
  route_of "$1"
  if [ "$1" = get ]; then
    WRK_ARGS=(-s /w/get.lua "http://$SVC_IP:8080" -- expect=200 "pattern=$ROUTE_PATTERN" "ids=$2")
  else
    WRK_ARGS=(-s /w/static.lua "http://$SVC_IP:8080$ROUTE_PATH" -- "expect=$ROUTE_EXPECT" "pattern=$ROUTE_PATTERN")
    [ "$ROUTE_METHOD" = GET ] || WRK_ARGS+=("method=$ROUTE_METHOD" "body=$ROUTE_BODY")
  fi
}

# Containers. Names and addresses are the harness's own, so nothing else on the host is touched.
NET=api-net; SUBNET=10.77.42.0/24
PG=api-pg; PG_IP=10.77.42.2
SVC=api-svc; SVC_IP=10.77.42.10
TOOLS=api-tools
OTLP=api-otlp; OTLP_IP=10.77.42.20
# PostgreSQL 17, by digest (README, "Pinned versions").
PG_IMAGE=${PG_IMAGE:-postgres:17.12@sha256:97fb53376be3e4fb1a8a61421daa69dcc3bf2fa39bda3259f5245f9a455af1a9}

SUBJECTS=${SUBJECTS:-bun putnami-ts elysia hono nestjs express fastify}

# profiles_of <subject>: the profiles a subject runs (api/SPEC.md, "Profiles"). putnami-ts's are the rungs of
# its ladder, in order (api/SPEC.md, "Ladder").
LADDER="bare minimal secure logged default observed"
profiles_of() {
  case $1 in
    putnami-ts) echo "$LADDER" ;;
    nestjs | express | fastify) echo "default minimal" ;;
    *) echo default ;;
  esac
}
# floor_of <subject>: the subject's side of the floor pair: minimal when it has one, else default. putnami-ts
# has two, bare and minimal (in_pairs).
floor_of() {
  case " $(profiles_of "$1") " in *" minimal "*) echo minimal ;; *) echo default ;; esac
}
# in_pairs <subject> <profile>: the profile is in a table of api/SPEC.md ("Pairs"): a competitor's floor, or a
# rung of putnami-ts's ladder.
in_pairs() { [ "$1" = putnami-ts ] || [ "$2" = "$(floor_of "$1")" ]; }
# The anchors (METHOD.md, section 5): every round runs them.
ANCHORS="bun putnami-ts"
db_of() { echo "api_${1//-/_}"; }
# image_of <subject> [<profile>]: api-<subject>. putnami-ts builds one image per profile,
# api-putnami-ts-<profile>: the routes its build generates serve the shape of one profile's server (build.sh).
# `observed` runs the `default` image: its build also generates the routes of that server with telemetry on.
image_of() {
  case $1/${2:-default} in
    putnami-ts/observed) echo "api-$1-default" ;;
    putnami-ts/*) echo "api-$1-${2:-default}" ;;
    *) echo "api-$1" ;;
  esac
}
# svc_env <subject> <profile>: sets SVC_ENV, the environment a profile adds to the service. putnami-ts
# `observed` names the OTLP collector: application() then adds the telemetry plugin by itself, with its
# documented defaults (api/SPEC.md, "Ladder").
svc_env() {
  SVC_ENV=()
  case $1/$2 in
    putnami-ts/observed) SVC_ENV=(-e "OTEL_EXPORTER_OTLP_ENDPOINT=http://$OTLP_IP:4318") ;;
  esac
}
# otlp_for <subject> <profile>: a fresh OTLP collector (tools/collector.py) on the generator cores when the
# profile pushes telemetry, none otherwise.
otlp_for() {
  docker rm -f "$OTLP" >/dev/null 2>&1 || true
  svc_env "$1" "$2"
  [ ${#SVC_ENV[@]} -gt 0 ] || return 0
  docker run -d --name "$OTLP" --network "$NET" --ip "$OTLP_IP" --cpuset-cpus="$GEN_CPUS" "$TOOLS" \
    python3 /w/collector.py 4318 >/dev/null
  tools python3 /w/wait.py "$OTLP_IP" 4318 30 /counts >/dev/null
}
# otlp_counts <file>: the pushes the collector received, when one runs.
otlp_counts() {
  docker inspect "$OTLP" >/dev/null 2>&1 || return 0
  tools curl -fsS "http://$OTLP_IP:4318/counts" >"$1" || true
}
log() { printf '%s %s\n' "$(date -u +%H:%M:%S)" "$*" >&2; }

# tools_on <cpus> <command...>, tools <command...>: runs the tools image on the given cores (tools: the
# probe cores), with the host's cgroups (to read the service's counters), the output directory and the
# conformance checks (api/harness/checks, at /checks) mounted. On Docker Desktop, the host is
# the Docker VM: its cgroups and its /proc/stat.
tools_on() {
  local cpus=$1; shift
  docker run --rm --network "$NET" --cpuset-cpus="$cpus" \
    -v /sys/fs/cgroup:/host/cgroup -v "$OUT:/out" -v "$API/fixtures:/fixtures:ro" -v "$API/harness/checks:/checks:ro" "$TOOLS" "$@"
}
tools() { tools_on "$PROBE_CPUS" "$@"; }

# sql <database> <statement>...: runs each statement in its own transaction, in one client session,
# and prints the rows unaligned.
sql() {
  local db=$1 args=(); shift
  for statement in "$@"; do args+=(-c "$statement"); done
  tools psql -v ON_ERROR_STOP=1 -qAt "postgres://bench:bench@$PG_IP:5432/$db?sslmode=disable" "${args[@]}"
}

# svc_start <subject> <profile> <condition>: starts the service container, without waiting.
svc_start() {
  local subject=$1 profile=$2 condition=$3 cpus
  case $condition in
    pinned) cpus=(--cpuset-cpus="$SVC_CPU") ;;
    quota) cpus=(--cpuset-cpus="$SVC_CPUS" --cpus=1) ;;
    *) echo "unknown condition $condition" >&2; return 1 ;;
  esac
  docker rm -f "$SVC" >/dev/null 2>&1 || true
  otlp_for "$subject" "$profile"
  docker run -d --name "$SVC" --network "$NET" --ip "$SVC_IP" "${cpus[@]}" --memory=1g \
    -e PORT=8080 -e PROFILE="$profile" ${SVC_ENV[@]+"${SVC_ENV[@]}"} \
    -e DATABASE_URL="postgres://bench:bench@$PG_IP:5432/$(db_of "$subject")?sslmode=disable" \
    "$(image_of "$subject" "$profile")" >/dev/null
}

# svc_wait: waits for the first 200 on /health, 120 s at most.
svc_wait() {
  tools python3 /w/wait.py "$SVC_IP" 8080 120 || { docker logs "$SVC" 2>&1 | tail -30 >&2; return 1; }
}

# svc_stop <log file>: keeps the service's log and the collector's counts (otlp.json beside it), removes the
# service's container.
svc_stop() {
  otlp_counts "$(dirname "$1")/otlp.json"
  # A profile that ships a request log writes a line per request, 50 MB a pass: keep the first and last 500 lines.
  docker logs "$SVC" 2>&1 | awk -v n=500 'NR <= n { print; next } { r[NR % n] = $0 }
    END { if (NR > 2 * n) printf "... %d lines left out ...\n", NR - 2 * n
          for (i = (NR > 2 * n ? NR - n + 1 : n + 1); i <= NR; i++) print r[i % n] }' >"$1" || true
  docker rm -f "$SVC" >/dev/null 2>&1 || true
}

svc_id() { docker inspect -f '{{.Id}}' "$SVC"; }

# seed <subject>: puts the table back to the 1,000 seeded tasks, vacuumed, and prints their ids.
seed() {
  sql "$(db_of "$1")" "TRUNCATE tasks" \
    "INSERT INTO tasks (title, done, created_at)
      SELECT 'Seeded task ' || g, g % 3 = 0, timestamptz '2026-01-01' + g * interval '1 minute'
      FROM generate_series(1, $SEED_TASKS) g" \
    "VACUUM ANALYZE tasks" "SELECT id FROM tasks"
}
