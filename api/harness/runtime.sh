#!/usr/bin/env bash
# One runtime pass: start the service, seed 1,000 tasks, then load each route (5 s warm-up, 20 s
# measured) with wrk on the generator cores. After `post`, delete the rows it added and vacuum.
# usage: runtime.sh <subject> <profile> <pinned|quota> <round> [<dir>]
# Writes <dir>/<route>.json (measure.py) and service.log. ROUTES picks the routes.
source "$(dirname "$0")/lib.sh"
subject=$1 profile=$2 condition=$3 round=$4
scenario=runtime; [ "$condition" = quota ] && scenario=runtime-quota
dir=${5:-$OUT/raw/$subject/$profile/$scenario/r$round}
mkdir -p "$dir"; rel=${dir#"$OUT"/}
db=$(db_of "$subject")

svc_start "$subject" "$profile" "$condition"
trap 'svc_stop "$dir/service.log"' EXIT
svc_wait
seed "$subject" >"$dir/ids.txt"
svc=$(svc_id); pg=$(docker inspect -f '{{.Id}}' "$PG")

for route in $ROUTES; do
  route_wrk "$route" "/out/$rel/ids.txt"
  log "runtime $subject/$profile $condition r$round $route"
  tools_on "$GEN_CPUS" env WARMUP_S="$WARMUP_S" MEASURE_S="$MEASURE_S" WRK_THREADS="$WRK_THREADS" \
    WRK_CONNS="$WRK_CONNS" WRK_TIMEOUT_S="$WRK_TIMEOUT_S" GEN_MAX="$GEN_MAX" python3 /w/measure.py "$svc" "$pg" "/out/$rel/$route.json" -- "${WRK_ARGS[@]}"
  if [ "$route" = post ]; then
    sql "$db" "DELETE FROM tasks WHERE title = 'load test task'" "VACUUM ANALYZE tasks" >/dev/null
  fi
  python3 - "$dir/$route.json" <<'PY' >&2
import json, sys
r = json.load(open(sys.argv[1]))
if r.get("cpu_per_request_us") is None:
    print("  no result:", r.get("invalid"))
else:
    print(f"  {r['cpu_per_request_us']:.1f} us/req, {r['peak_rps']:.0f} req/s, gen {r['generator_share']:.0%},"
          f" pg {r['postgres_cores']:.2f} cores, {'valid' if r['valid'] else 'INVALID: ' + '; '.join(r['invalid'])}")
PY
done
