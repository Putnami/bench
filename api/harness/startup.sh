#!/usr/bin/env bash
# Start-up: N cold starts of the service, pinned to one core, against a migrated database. A poller
# already running polls /health every 5 ms; time zero is Docker's start event of the container.
# usage: startup.sh <subject> <profile> <round> <starts> [<dir>]
# Writes <dir>/starts.jsonl (one line per start) and the log of the last start.
source "$(dirname "$0")/lib.sh"
subject=$1 profile=$2 round=$3 starts=$4
dir=${5:-$OUT/raw/$subject/$profile/startup/r$round}
mkdir -p "$dir"; : >"$dir/starts.jsonl"
db=$(db_of "$subject")
POLL=api-poll
events=
cleanup() {
  [ -z "$events" ] || kill "$events" 2>/dev/null || true
  docker rm -f "$POLL" >/dev/null 2>&1 || true; svc_stop "$dir/service.log"; docker rm -f "$OTLP" >/dev/null 2>&1 || true
}
trap cleanup EXIT

# A database the service has not migrated yet gets one unmeasured start first.
if [ -z "$(sql "$db" "SELECT to_regclass('tasks')")" ]; then
  svc_start "$subject" "$profile" pinned && svc_wait && svc_stop "$dir/migrate.log"
fi

otlp_for "$subject" "$profile"   # a profile that pushes telemetry starts with its collector up (sets SVC_ENV)
for i in $(seq "$starts"); do
  docker rm -f "$SVC" "$POLL" >/dev/null 2>&1 || true
  docker create --name "$SVC" --network "$NET" --ip "$SVC_IP" --cpuset-cpus="$SVC_CPU" --memory=1g \
    -e PORT=8080 -e PROFILE="$profile" ${SVC_ENV[@]+"${SVC_ENV[@]}"} \
    -e DATABASE_URL="postgres://bench:bench@$PG_IP:5432/$db?sslmode=disable" "$(image_of "$subject" "$profile")" >/dev/null
  id=$(svc_id)
  docker run -d --name "$POLL" --network "$NET" --cpuset-cpus="$PROBE_CPUS" -v /sys/fs/cgroup:/host/cgroup:ro \
    "$TOOLS" python3 /w/startup.py "$SVC_IP" 8080 "$id" 60 >/dev/null
  until docker logs "$POLL" 2>/dev/null | grep -q polling; do sleep 0.05; done
  # Docker keeps a short event history when the host is busy: listen to the start event live, from
  # before the start, rather than ask for it afterwards.
  docker events --since "$(date +%s)" --filter container="$id" --filter event=start --format '{{.TimeNano}}' >"$dir/start.ns" &
  events=$!
  docker start "$SVC" >/dev/null
  docker wait "$POLL" >/dev/null
  for _ in $(seq 100); do [ -s "$dir/start.ns" ] && break; sleep 0.05; done
  kill "$events" 2>/dev/null || true; wait "$events" 2>/dev/null || true; events=
  start_ns=$(head -1 "$dir/start.ns"); rm -f "$dir/start.ns"
  [ -n "$start_ns" ] || { log "startup $subject/$profile r$round #$i: no start event from Docker"; exit 1; }
  docker logs "$POLL" 2>/dev/null | tail -1 | python3 -c '
import json, sys
r = json.loads(sys.stdin.read()); start = int(sys.argv[1]); r["start_ns"] = start; r["start"] = int(sys.argv[2])
if "ready_ns" in r: r["start_to_ready_ms"] = (r["ready_ns"] - start) / 1e6
if "first_query_ns" in r: r["start_to_first_query_ms"] = (r["first_query_ns"] - start) / 1e6
if "memory_idle_bytes" in r: r["memory_idle_mib"] = r["memory_idle_bytes"] / 2**20
print(json.dumps(r))' "$start_ns" "$i" >>"$dir/starts.jsonl"
  log "startup $subject/$profile r$round #$i: $(tail -1 "$dir/starts.jsonl" | python3 -c 'import json,sys; r=json.load(sys.stdin); print("ready %.0f ms, first query %.0f ms, first request %.1f ms, idle %.0f MiB" % (r.get("start_to_ready_ms",-1), r.get("start_to_first_query_ms",-1), r.get("first_request_ms",-1), r.get("memory_idle_mib",-1)))')"
done
