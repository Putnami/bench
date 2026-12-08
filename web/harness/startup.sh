#!/usr/bin/env bash
# Start-up: N cold starts of part A's image, pinned to one core. A poller already running polls /health
# every 5 ms; time zero is Docker's start event of the container. The first real request is GET /.
# usage: startup.sh <subject> <profile> <round> <starts> [<dir>]
# Writes <dir>/starts.jsonl (one line per start) and the log of the last start.
source "$(dirname "$0")/lib.sh"
subject=$1 profile=$2 round=$3 starts=$4
dir=${5:-$OUT/raw/$subject/$profile/startup/r$round}
mkdir -p "$dir"; : >"$dir/starts.jsonl"
part=render; [ -d "$WEB/subjects/$(base_of "$subject")/render" ] || part=cache
cleanup() { docker rm -f "$POLL" >/dev/null 2>&1 || true; svc_stop "$dir/service.log"; }
trap cleanup EXIT

for i in $(seq "$starts"); do
  docker rm -f "$SVC" "$POLL" >/dev/null 2>&1 || true
  svc_args "$subject" "$profile" "$part" pinned
  docker create --name "$SVC" --network "$NET" --ip "$SVC_IP" "${SVC_ARGS[@]}" >/dev/null
  id=$(svc_id)
  docker run -d --name "$POLL" --network "$NET" --cpuset-cpus="$PROBE_CPUS" -e UA="$UA" -v /sys/fs/cgroup:/host/cgroup:ro \
    "$TOOLS" python3 /w/startup.py "$SVC_IP" 8080 "$id" 60 / >/dev/null
  until docker logs "$POLL" 2>/dev/null | grep -q polling; do sleep 0.05; done
  since=$(date +%s)
  docker start "$SVC" >/dev/null
  docker wait "$POLL" >/dev/null
  start_ns=$(docker events --since "$since" --until "$(($(date +%s) + 1))" --filter container="$id" --filter event=start --format '{{.TimeNano}}' | head -1)
  docker logs "$POLL" 2>/dev/null | tail -1 | python3 -c '
import json, sys
r = json.loads(sys.stdin.read()); start = int(sys.argv[1]); r["start_ns"] = start; r["start"] = int(sys.argv[2]); r["part"] = sys.argv[3]
if "ready_ns" in r: r["start_to_ready_ms"] = (r["ready_ns"] - start) / 1e6
if "first_query_ns" in r: r["start_to_first_query_ms"] = (r["first_query_ns"] - start) / 1e6
if "memory_idle_bytes" in r: r["memory_idle_mib"] = r["memory_idle_bytes"] / 2**20
print(json.dumps(r))' "$start_ns" "$i" "$part" >>"$dir/starts.jsonl"
  log "startup $subject/$profile r$round #$i: $(tail -1 "$dir/starts.jsonl" | python3 -c 'import json,sys; r=json.load(sys.stdin); print("ready %.0f ms, first page %.0f ms, first request %.1f ms, idle %.0f MiB" % (r.get("start_to_ready_ms",-1), r.get("start_to_first_query_ms",-1), r.get("first_request_ms",-1), r.get("memory_idle_mib",-1)))')"
done
