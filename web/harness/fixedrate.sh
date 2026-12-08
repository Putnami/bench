#!/usr/bin/env bash
# One fixed-rate pass of one part: each page at the rate $OUT/rates.json gives it (campaign.sh copies
# web/harness/rates.json there: the rates of web/SPEC.md), oha on the generator cores, service pinned to 1 CPU.
# usage: fixedrate.sh <subject> <profile> <part> <round> [<dir>]
# Writes <dir>/<part>-<page>.json (rate.py), which checks the shape of the answers against pattern_of.
# A page without a rate is skipped.
source "$(dirname "$0")/lib.sh"
subject=$1 profile=$2 part=$3 round=$4
dir=${5:-$OUT/raw/$subject/$profile/fixed-rate/r$round}
mkdir -p "$dir"; rel=${dir#"$OUT"/}
[ -f "$OUT/rates.json" ] || { echo "no $OUT/rates.json: copy web/harness/rates.json there" >&2; exit 1; }

svc_start "$subject" "$profile" "$part" pinned
trap 'svc_stop "$dir/$part-service.log"' EXIT
svc_wait
svc=$(svc_id)

for page in ${PAGES:-$(pages_of "$part" runtime)}; do
  rate=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get(sys.argv[2], ""))' "$OUT/rates.json" "$part:$(path_of "$page")")
  [ -n "$rate" ] || continue
  users=""; case $page in user-*) users=$USERS ;; esac
  log "fixed-rate $subject/$profile $part r$round $page at $rate/s"
  tools_on "$GEN_CPUS" env WARMUP_S="$WARMUP_S" RATE_S="$RATE_S" WRK_THREADS="$WRK_THREADS" \
    python3 /w/rate.py "$svc" "http://$SVC_IP:8080$(path_of "$page")" "$rate" "$(pattern_of "$part" "$page")" \
    "/out/$rel/$part-$page.json" $users
  python3 -c '
import json, sys
r = json.load(open(sys.argv[1]))
print("  p50 %s ms, p99 %s ms, %s" % (round(r.get("latency_p50_ms") or -1, 2), round(r.get("latency_p99_ms") or -1, 2),
      "valid" if r["valid"] else "INVALID: " + "; ".join(r["invalid"])), file=sys.stderr)' "$dir/$part-$page.json"
done
