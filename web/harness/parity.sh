#!/usr/bin/env bash
# Parity check (web/SPEC.md): each part of each subject and profile, on a fresh container, answers
# every page with the spec's visible text. Writes $OUT/parity/<subject>-<profile>-<part>.json and
# exits 1 when one fails; a subject that fails does not reach the measures. The json also records the
# headers probe (tools/parity.py) and log_lines: the lines the service logged during the check.
# usage: parity.sh [<subject>...]
source "$(dirname "$0")/lib.sh"
[ $# -gt 0 ] || set -- $SUBJECTS
mkdir -p "$OUT/parity"
failed=0
trap 'docker rm -f "$SVC" >/dev/null 2>&1 || true' EXIT
for subject in "$@"; do
  for profile in $(profiles_of "$subject"); do
    for part in $(parts_of "$subject"); do
      name=$subject-$profile-$part
      svc_start "$subject" "$profile" "$part" pinned
      lines=0 variants=()
      for page in $(variants_of "$subject" "$part"); do variants+=("$(path_of "$page")"); done
      if svc_wait && lines=$(svc_log_lines) && tools python3 /w/parity.py "$part" "http://$SVC_IP:8080" "/out/parity/$name.json" ${variants[@]+"${variants[@]}"}; then
        log "parity $name: ok"
      else
        log "parity $name: FAILED ($OUT/parity/$name.json)"; failed=1
      fi
      sleep 1   # a logger may write after the answer
      [ -f "$OUT/parity/$name.json" ] && tools python3 -c 'import json,sys
p = sys.argv[1]; d = json.load(open(p)); d["log_lines"] = int(sys.argv[2])
d["log_lines_per_request"] = round(d["log_lines"] / d["requests"], 2) if d.get("requests") else None
json.dump(d, open(p, "w"), indent=1)' "/out/parity/$name.json" "$(( $(svc_log_lines) - lines ))"
      svc_stop "$OUT/parity/$name.log"
    done
  done
done
exit $failed
