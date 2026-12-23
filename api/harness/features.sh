#!/usr/bin/env bash
# Feature probes (api/SPEC.md, "Feature probes") on one subject and profile, the service pinned to one core.
# 1. 20 requests that succeed: the request id headers of their answers (requests.json), and the lines the service
#    writes while it answers them (request-log.txt).
# 2. The probes of the protections (probes.json).
# 3. A graceful stop, which flushes the telemetry of a profile that pushes it, then the collector's counts
#    (otlp.json).
# usage: features.sh <subject> <profile> [<dir>]   Writes <dir>/features.json (features.py report).
source "$(dirname "$0")/lib.sh"
subject=$1 profile=$2
dir=${3:-$OUT/raw/$subject/$profile/features/r1}
mkdir -p "$dir"
svc_start "$subject" "$profile" pinned
trap 'svc_stop "$dir/service.log"' EXIT
svc_wait
before=$(docker logs "$SVC" 2>&1 | wc -l)
tools python3 /w/features.py requests "$SVC_IP" 8080 >"$dir/requests.json"
sleep 2 # a log line written after its answer
docker logs "$SVC" 2>&1 | tail -n +"$((before + 1))" >"$dir/request-log.txt"
tools python3 /w/features.py probes "$SVC_IP" 8080 >"$dir/probes.json"
docker stop -t 20 "$SVC" >/dev/null
otlp_counts "$dir/otlp.json"
python3 "$HARNESS/tools/features.py" report "$dir" >"$dir/features.json"
log "features $subject/$profile: $(python3 -c 'import json,sys; print(" ".join(f"{k}={v}" for k, v in json.load(open(sys.argv[1]))["features"].items()))' "$dir/features.json")"
