#!/usr/bin/env bash
# One cache-behavior pass (part B): on a fresh container pinned to 1 CPU, cache.py (headers and 304,
# CSP on a cache hit, user isolation, ISR freshness, on-demand revalidation and its rebuild, miss against
# hit), then the hydration check in Chromium (browser.cjs hydrate).
# The variants of /isr the subject has get the ISR freshness check too.
# usage: cache.sh <subject> <profile> <round> [<dir>]   Writes <dir>/cache.json and <dir>/hydrate.json.
source "$(dirname "$0")/lib.sh"
subject=$1 profile=$2 round=$3
dir=${4:-$OUT/raw/$subject/$profile/cache-behavior/r$round}
mkdir -p "$dir"; rel=${dir#"$OUT"/}

svc_start "$subject" "$profile" cache pinned
trap 'svc_stop "$dir/service.log"' EXIT
svc_wait
log "cache-behavior $subject/$profile r$round"
variants=()
for page in $(variants_of "$subject" cache); do variants+=("$(path_of "$page")"); done
tools python3 /w/cache.py "http://$SVC_IP:8080" "/out/$rel/cache.json" "$(svc_id)" ${variants[@]+"${variants[@]}"}
browser node /w/browser.cjs hydrate "http://$SVC_IP:8080" "/out/$rel/hydrate.json"
python3 - "$dir" <<'PY' >&2
import json, sys
c, h = json.load(open(sys.argv[1] + "/cache.json")), json.load(open(sys.argv[1] + "/hydrate.json"))
iso = {k: v["wrong_user"] for k, v in c["isolation"].items()}
pub = c["publish"]
print(f"  wrong user {iso}, publish: rebuilt by {pub.get('paid_by')}, first read {pub.get('first_get_ms_p50')} ms,"
      f" rebuild {pub.get('rebuild_cpu_us')} µs CPU, {pub.get('rebuild_equivalents')} rebuild equivalents for 64 readers;"
      f" 304 on {[k for k, v in c['headers'].items() if v.get('conditional_status') == 304]};"
      f" isr generations {c['isr']['generations']},"
      f" hydrated {sum(v['hit']['hydrated'] is True for k, v in h.items() if k != 'browser')}/5 on a hit")
PY
