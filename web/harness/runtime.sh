#!/usr/bin/env bash
# One runtime pass of one part: start the service, then load each page (warm-up, then the measured
# window) with wrk on the generator cores. Part B pages are cache hits after the warm-up; the user
# pages go through 1,000 users in turn, each user's page requested once before the warm-up, and
# user-one is /user/cached for user 1 alone. In part B, measure.py counts the calls of fetchRows during
# each window, through the Engine's socket (DOCKER_SOCK): it signals the service and reads its log.
# usage: runtime.sh <subject> <profile> <part> <pinned|quota> <round> [<dir>]
# Writes <dir>/<part>-<page>.json (measure.py) and <part>-service.log. PAGES picks pages.
source "$(dirname "$0")/lib.sh"
subject=$1 profile=$2 part=$3 condition=$4 round=$5
scenario=runtime; [ "$condition" = quota ] && scenario=runtime-quota
dir=${6:-$OUT/raw/$subject/$profile/$scenario/r$round}
mkdir -p "$dir"; rel=${dir#"$OUT"/}

svc_start "$subject" "$profile" "$part" "$condition"
trap 'svc_stop "$dir/$part-service.log"' EXIT
svc_wait
svc=$(svc_id)
count_fetches=0
if [ "$part" = cache ]; then
  count_fetches=1
  TOOLS_ARGS=(-v "$DOCKER_SOCK:/var/run/docker.sock")
fi

# The variants of a page come last, so the spec's pages run on the same service as in every other subject.
for page in ${PAGES:-$(pages_of "$part" runtime) $(variants_of "$subject" "$part")}; do
  url=http://$SVC_IP:8080$(path_of "$page")
  case $page in
    user-one) args=(-s /w/users.lua "$url" -- expect=200 "pattern=$(pattern_of "$part" "$page")" users=1) ;;
    user-*) args=(-s /w/users.lua "$url" -- expect=200 "pattern=$(pattern_of "$part" "$page")" "users=$USERS") ;;
    *) args=(-s /w/page.lua "$url" -- expect=200 "pattern=$(pattern_of "$part" "$page")") ;;
  esac
  log "runtime $subject/$profile $part $condition r$round $page"
  tools_on "$GEN_CPUS" env WARMUP_S="$WARMUP_S" MEASURE_S="$MEASURE_S" WRK_THREADS="$WRK_THREADS" \
    WRK_CONNS="$WRK_CONNS" WRK_TIMEOUT_S="$WRK_TIMEOUT_S" GEN_MAX="$GEN_MAX" \
    COUNT_FETCHES="$count_fetches" FETCH_PROBE_URL="http://$SVC_IP:8080$(path_of user-live)" \
    python3 /w/measure.py "$svc" "/out/$rel/$part-$page.json" -- -H "User-Agent: $UA" "${args[@]}"
  python3 - "$dir/$part-$page.json" <<'PY' >&2
import json, sys
r = json.load(open(sys.argv[1]))
if r.get("cpu_per_request_us") is None:
    print("  no result:", r.get("invalid"))
else:
    fetches = f", {r['fetches_per_request']:.4f} fetches/req" if r.get("fetches_per_request") is not None else ""
    print(f"  {r['cpu_per_request_us']:.1f} us/req, {r['peak_rps']:.0f} req/s, {r['memory_under_load_mib'] or 0:.0f} MiB{fetches},"
          f" gen {r['generator_share']:.0%}, {'valid' if r['valid'] else 'INVALID: ' + '; '.join(r['invalid'])}")
PY
done
