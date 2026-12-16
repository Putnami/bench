#!/usr/bin/env bash
# One fixed-rate pass: start the service, seed 1,000 tasks, then each route at the rate $OUT/rates.json gives
# it (campaign.sh copies api/harness/rates.json there), oha on the generator cores, service pinned to 1 CPU.
# After `post`, delete the rows it added and vacuum, as runtime.sh does.
# usage: fixedrate.sh <subject> <profile> <round> [<dir>]
# Writes <dir>/<route>.json (rate.py) and service.log. A route without a rate is skipped. ROUTES picks the routes.
source "$(dirname "$0")/lib.sh"
subject=$1 profile=$2 round=$3
dir=${4:-$OUT/raw/$subject/$profile/fixed-rate/r$round}
mkdir -p "$dir"; rel=${dir#"$OUT"/}
db=$(db_of "$subject")
[ -f "$OUT/rates.json" ] || { echo "no $OUT/rates.json: copy api/harness/rates.json there" >&2; exit 1; }

svc_start "$subject" "$profile" pinned
trap 'svc_stop "$dir/service.log"' EXIT
svc_wait
seed "$subject" >"$dir/ids.txt"
svc=$(svc_id)

for route in $ROUTES; do
  rate=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get(sys.argv[2], ""))' "$OUT/rates.json" "$route")
  [ -n "$rate" ] || continue
  route_wrk "$route" "/out/$rel/ids.txt"
  extra=(--method "$ROUTE_METHOD")
  [ -n "$ROUTE_BODY" ] && extra+=(--body "$ROUTE_BODY")
  [ "$route" = get ] && extra+=(--ids "/out/$rel/ids.txt")
  log "fixed-rate $subject/$profile r$round $route at $rate/s"
  tools_on "$GEN_CPUS" env WARMUP_S="$WARMUP_S" RATE_S="$RATE_S" WRK_THREADS="$WRK_THREADS" \
    python3 /w/rate.py "$svc" "/out/$rel/$route.json" "$rate" "$ROUTE_EXPECT" "$ROUTE_PATTERN" \
    "http://$SVC_IP:8080$ROUTE_PATH" "${extra[@]}" -- "${WRK_ARGS[@]}"
  if [ "$route" = post ]; then
    sql "$db" "DELETE FROM tasks WHERE title = 'load test task'" "VACUUM ANALYZE tasks" >/dev/null
  fi
  python3 -c '
import json, sys
r = json.load(open(sys.argv[1]))
print("  p50 %s ms, p99 %s ms, %s" % (round(r.get("latency_p50_ms") or -1, 2), round(r.get("latency_p99_ms") or -1, 2),
      "valid" if r["valid"] else "INVALID: " + "; ".join(r["invalid"])), file=sys.stderr)' "$dir/$route.json"
done
