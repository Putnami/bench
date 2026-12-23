#!/usr/bin/env bash
# Settings and helpers shared by the web harness. Every script sources this file.
set -euo pipefail
HARNESS=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
WEB=$(dirname "$HARNESS")
ROOT=$(dirname "$WEB")
OUT=${BENCH_OUT:-$ROOT/out/local}
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)

# Core layout (METHOD.md, section 3), by the CPU count of the Docker host: 16 or more, the reference
# layout; 10 to 15, the workstation layout (harness README, "Cores"). Each variable overrides its layout.
if [ -z "${SVC_CPU:-}" ] || [ -z "${SVC_CPUS:-}" ] || [ -z "${GEN_CPUS:-}" ] || [ -z "${PROBE_CPUS:-}" ]; then
  host_cpus=$(docker info --format '{{.NCPU}}')
  # A Docker daemon on this Linux host counts the CPUs it may run on: tune.sh keeps it on the house
  # cores (systemd CPUAffinity), so it counts 2. Its containers run on the cores of their cpuset.
  if [ "$(uname -s)" = Linux ] && [ -z "${DOCKER_HOST:-}" ] && [ "$(docker info --format '{{.OperatingSystem}}')" != "Docker Desktop" ]; then
    host_cpus=$(getconf _NPROCESSORS_ONLN)
  fi
  if [ "$host_cpus" -ge 16 ]; then layout=(2 2-5 6-9 14-15)
  elif [ "$host_cpus" -ge 10 ]; then layout=(2 2-5 6-7 8-9)
  else echo "the Docker host has $host_cpus CPUs: set SVC_CPU, SVC_CPUS, GEN_CPUS and PROBE_CPUS" >&2; exit 1
  fi
  SVC_CPU=${SVC_CPU:-${layout[0]}}       # the service at 1 CPU
  SVC_CPUS=${SVC_CPUS:-${layout[1]}}     # the four service cores (quota condition)
  GEN_CPUS=${GEN_CPUS:-${layout[2]}}     # load generators
  PROBE_CPUS=${PROBE_CPUS:-${layout[3]}} # probes, start-up poller, Chromium
fi

# cpu_count <cpuset>: the cores of a cpuset list, such as 6-9 or 6,7.
cpu_count() {
  local n=0 r
  for r in ${1//,/ }; do
    case $r in *-*) n=$((n + ${r#*-} - ${r%-*} + 1)) ;; *) n=$((n + 1)) ;; esac
  done
  echo "$n"
}

# Load (METHOD.md, section 4).
WRK_THREADS=${WRK_THREADS:-$(cpu_count "$GEN_CPUS")} # one wrk thread per generator core
WRK_CONNS=${WRK_CONNS:-64}
WRK_TIMEOUT_S=${WRK_TIMEOUT_S:-30}
WARMUP_S=${WARMUP_S:-5}
MEASURE_S=${MEASURE_S:-20}
RATE_S=${RATE_S:-20}                 # the fixed-rate window
GEN_MAX=${GEN_MAX:-0.8}              # a generator above this share of its threads' CPU invalidates the pass
USERS=1000                           # the users the part B user pages rotate through
DOCKER_SOCK=${DOCKER_SOCK:-/var/run/docker.sock} # the Engine's socket, mounted in the tools to count fetchRows (runtime.sh)
# Every client sends a browser User-Agent: bot detection (isbot in React Router and TanStack Start,
# react-streaming in Vike) answers a crawler, or a request without a User-Agent, with a buffered document.
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36'

# Containers. Names and addresses are the harness's own, so nothing else on the host is touched.
NET=web-net; SUBNET=10.77.43.0/24
SVC=web-svc; SVC_IP=10.77.43.10
POLL=web-poll
TOOLS=web-tools
BROWSER=web-browser

SUBJECTS=${SUBJECTS:-putnami-web next next-pages next-cc react-router tanstack-start astro vike waku react-floor react-floor-node}
# The subjects of a campaign on Bun (METHOD.md, section 2): the Bun variant of each subject on Node.js, putnami-web
# and react-floor. campaign.sh --runtime bun picks them.
BUN_SUBJECTS="putnami-web next-bun next-pages-bun next-cc-bun react-router-bun tanstack-start-bun astro-bun vike-bun waku-bun react-floor"
PARTS=${PARTS:-render cache}

# base_of <subject>: the folder under web/subjects. A runtime variant, <subject>-node or <subject>-bun, builds the
# sources of <subject> for that runtime: react-floor-node builds react-floor's, next-bun builds next's.
base_of() { case $1 in *-node | *-bun) echo "${1%-*}" ;; *) echo "$1" ;; esac; }
# target_of <subject>: the Dockerfile target, empty for a Dockerfile without targets. A runtime variant builds the
# target named after its runtime; react-floor builds its bun target.
target_of() { case $1 in react-floor) echo bun ;; *-node) echo node ;; *-bun) echo bun ;; *) echo "" ;; esac; }
# parts_of <subject>: the parts (render: part A, cache: part B) the subject has, among $PARTS.
parts_of() {
  local p out=""
  for p in $PARTS; do [ -d "$WEB/subjects/$(base_of "$1")/$p" ] && out="$out $p"; done
  echo $out
}
# profiles_of <subject>: default, and each profile of the subject. A profile is a profiles/<name>.env (runtime
# variables, docker run --env-file), a profiles/<name>.build (docker build options: the profile has its own
# image), or both.
profiles_of() {
  local f out=default
  for f in "$WEB/subjects/$(base_of "$1")"/profiles/*.env "$WEB/subjects/$(base_of "$1")"/profiles/*.build; do
    [ -f "$f" ] || continue
    f=$(basename "${f%.*}")
    case " $out " in *" $f "*) ;; *) out="$out $f" ;; esac
  done
  echo "$out"
}
# build_opts_of <subject> <profile>: the docker build options of a profile, empty without profiles/<profile>.build.
# One option per line, no spaces in a value, # starts a comment line.
build_opts_of() {
  local f=$WEB/subjects/$(base_of "$1")/profiles/$2.build
  [ -f "$f" ] && grep -v '^[[:space:]]*#' "$f" | xargs || true
}
# image_of <subject> <part> [<profile>]: web-<subject>-<part>, or web-<subject>-<part>-<profile> for a profile
# that has its own image.
image_of() {
  if [ -n "${3:-}" ] && [ -f "$WEB/subjects/$(base_of "$1")/profiles/$3.build" ]; then echo "web-$1-$2-$3"; else echo "web-$1-$2"; fi
}

# compared_of <subject>: the profile the summary compares across subjects, its floor-pair side (web/SPEC.md,
# "Pairs"): minimal when the subject has one, else default.
compared_of() {
  case " $(profiles_of "$1") " in *" minimal "*) echo minimal ;; *) echo default ;; esac
}
# The anchors (METHOD.md, section 5), and the pages of each scenario that does not load every page
# (web/SPEC.md, "Scenarios"): the representative pages, the pages of the quota condition, and the fixed rates.
ANCHORS="react-floor putnami-web"
sample_of() { case $1 in render) echo "home table-1000" ;; cache) echo "static user-live" ;; esac; }
quota_of() { case $1 in render) echo "home table-1000" ;; cache) echo "" ;; esac; }
RATES=$HARNESS/rates.json

# pages_of <part> [runtime]: the pages of a part. The runtime scenarios leave part B's /health out: the
# same server answers it in part A. They add user-one, /user/cached for user 1 alone: the control of
# user-cached, which goes through 1,000 users (web/SPEC.md, "Scenarios").
pages_of() {
  case $1 in
    render) echo "health home table-100 table-1000 nested stream" ;;
    cache) [ "${2:-}" = runtime ] && echo "home static isr tagged user-cached user-one user-live" || echo "health home static isr tagged user-cached user-live" ;;
  esac
}
# variants_of <subject> <part>: the variants of a page the subject has beside the spec's pages (web/SPEC.md,
# "Variants of a page"). runtime.sh, parity.sh and cache.sh add them; no table that compares subjects shows them.
variants_of() {
  case $(base_of "$1")/$2 in next-cc/cache) echo "isr-short isr-page" ;; esac
}
path_of() {
  case $1 in
    health) echo /health ;; home) echo / ;; table-100) echo /table/100 ;; table-1000) echo /table/1000 ;;
    nested) echo /nested/a/b/c ;; stream) echo /stream ;; static) echo /static ;; isr) echo /isr ;;
    isr-short) echo /isr/short ;; isr-page) echo /isr/page ;;
    tagged) echo /tagged ;; user-cached | user-one) echo /user/cached ;; user-live) echo /user/live ;;
  esac
}
# pattern_of <part> <page>: a Lua pattern the body of a right answer matches (checked on 1 answer in 100).
# React separates adjacent text nodes with <!-- -->, so the patterns hold one text node each.
pattern_of() {
  case $1/$2 in
    */health) echo '^ok' ;;
    render/home) echo 'Hello SSR' ;;
    render/table-100) echo 'Item 100<' ;;
    render/table-1000) echo 'Item 1000<' ;;
    render/nested) echo '#l3%-5' ;;
    render/stream) echo '50</li>' ;;
    cache/home) echo 'Hello cache' ;;
    cache/static | cache/isr | cache/isr-* | cache/tagged) echo 'Item 1000<' ;;
    cache/user-*) echo 'item 100<' ;;
  esac
}
log() { printf '%s %s\n' "$(date -u +%H:%M:%S)" "$*" >&2; }

# tools_on <cpus> <command...>, tools <command...>: runs the tools image on the given cores (tools: the
# probe cores), with the host's cgroups (to read the service's counters) and the output directory
# mounted. On Docker Desktop, the host is the Docker VM: its cgroups and its /proc/stat. TOOLS_ARGS, an
# array, adds docker run arguments: runtime.sh mounts the Engine's socket there for part B.
tools_on() {
  local cpus=$1; shift
  docker run --rm --network "$NET" --cpuset-cpus="$cpus" -e UA="$UA" -v /sys/fs/cgroup:/host/cgroup -v "$OUT:/out" \
    ${TOOLS_ARGS[@]+"${TOOLS_ARGS[@]}"} "$TOOLS" "$@"
}
tools() { tools_on "$PROBE_CPUS" "$@"; }
# browser <command...>: runs the Chromium image on the probe cores.
browser() {
  docker run --rm --network "$NET" --cpuset-cpus="$PROBE_CPUS" --shm-size=1g --init -e UA="$UA" -v "$OUT:/out" "$BROWSER" "$@"
}

# svc_args <subject> <profile> <part> <condition>: sets SVC_ARGS, the docker run arguments of the service.
svc_args() {
  local subject=$1 profile=$2 part=$3 condition=$4 env_file
  case $condition in
    pinned) SVC_ARGS=(--cpuset-cpus="$SVC_CPU") ;;
    quota) SVC_ARGS=(--cpuset-cpus="$SVC_CPUS" --cpus=1) ;;
    *) echo "unknown condition $condition" >&2; return 1 ;;
  esac
  SVC_ARGS+=(--memory=1g -e PORT=8080 -e PROFILE="$profile")
  env_file=$WEB/subjects/$(base_of "$subject")/profiles/$profile.env
  if [ -f "$env_file" ]; then SVC_ARGS+=(--env-file "$env_file"); fi
  SVC_ARGS+=("$(image_of "$subject" "$part" "$profile")")
}

# svc_start <subject> <profile> <part> <condition>: starts the service container, without waiting.
svc_start() {
  docker rm -f "$SVC" >/dev/null 2>&1 || true
  svc_args "$@"
  docker run -d --name "$SVC" --network "$NET" --ip "$SVC_IP" "${SVC_ARGS[@]}" >/dev/null
}

# svc_wait: waits for the first 200 on /health, 120 s at most.
svc_wait() {
  tools python3 /w/wait.py "$SVC_IP" 8080 120 || { docker logs "$SVC" 2>&1 | tail -30 >&2; return 1; }
}

svc_log_lines() { docker logs "$SVC" 2>&1 | wc -l | tr -d ' '; }

# svc_stop <log file>: keeps the service's log, removes the container.
svc_stop() {
  docker logs "$SVC" >"$1" 2>&1 || true
  docker rm -f "$SVC" >/dev/null 2>&1 || true
}

svc_id() { docker inspect -f '{{.Id}}' "$SVC"; }
