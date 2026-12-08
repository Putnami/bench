#!/usr/bin/env bash
# One browser pass (part C): Chromium on the probe cores, CPU slowed 4 times, LOADS loads per page
# (default 10) after one unmeasured load. Part A's image for its per-request pages / and /table/100; part
# B's for its document page /, and its interactive pages /static and /user/cached (cookie uid=7) (web/SPEC.md,
# "Page classes"). The service is pinned to 1 CPU.
# usage: browser.sh <subject> <profile> <round> [<dir>]   Writes <dir>/<part>.json.
source "$(dirname "$0")/lib.sh"
subject=$1 profile=$2 round=$3
dir=${4:-$OUT/raw/$subject/$profile/browser/r$round}
mkdir -p "$dir"; rel=${dir#"$OUT"/}
trap 'docker rm -f "$SVC" >/dev/null 2>&1 || true' EXIT
for part in $(parts_of "$subject"); do
  case $part in render) pages=/,/table/100 ;; cache) pages=/,/static,/user/cached@7 ;; esac
  svc_start "$subject" "$profile" "$part" pinned
  svc_wait
  log "browser $subject/$profile $part r$round: $pages"
  browser node /w/browser.cjs measure "http://$SVC_IP:8080" "/out/$rel/$part.json" "${LOADS:-10}" "$pages"
  svc_stop "$dir/$part-service.log"
  python3 -c '
import json, sys
r = json.load(open(sys.argv[1]))
for path, v in r.items():
    if path != "browser":
        print("  %s: lcp %s ms, tbt %s ms, html %s B, js %s B gzip, hydrated %s%s" % (path, v["lcp_ms"], v["tbt_ms"],
              v["html_bytes"], v["client_js_gzip_bytes"], v["hydrated"], "" if v["valid"] else " INVALID"), file=sys.stderr)' "$dir/$part.json"
done
