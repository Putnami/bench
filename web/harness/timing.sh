#!/usr/bin/env bash
# One timing pass of one part: unloaded, one client on the probe cores, service pinned to 1 CPU. Each
# page: 20 requests to warm up, then 50 measured (timing.py). The user pages carry the cookie uid=7.
# usage: timing.sh <subject> <profile> <part> <round> [<dir>]   Writes <dir>/<part>-<page>.json.
source "$(dirname "$0")/lib.sh"
subject=$1 profile=$2 part=$3 round=$4
dir=${5:-$OUT/raw/$subject/$profile/timing/r$round}
mkdir -p "$dir"; rel=${dir#"$OUT"/}

svc_start "$subject" "$profile" "$part" pinned
trap 'svc_stop "$dir/$part-service.log"' EXIT
svc_wait
for page in ${PAGES:-$(pages_of "$part")}; do
  uid=""; case $page in user-*) uid=7 ;; esac
  tools python3 /w/timing.py "http://$SVC_IP:8080$(path_of "$page")" "/out/$rel/$part-$page.json" $uid
done
log "timing $subject/$profile $part r$round: $(python3 -c '
import glob, json, sys
rows = [(p.rsplit("/", 1)[1][:-5], json.load(open(p))) for p in sorted(glob.glob(sys.argv[1] + "/" + sys.argv[2] + "-*.json"))]
print(", ".join("%s %.1f/%.1f/%.1f ms%s" % (n, r["ttfb_ms"], r["first_content_ms"], r["last_byte_ms"], "" if r["valid"] else " INVALID") for n, r in rows))' "$dir" "$part")"
