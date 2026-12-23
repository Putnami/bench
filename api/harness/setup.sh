#!/usr/bin/env bash
# Start what every pass shares: the network, PostgreSQL 17 on its cores with one database per
# subject, and the tools image. Idempotent.
source "$(dirname "$0")/lib.sh"
docker network inspect "$NET" >/dev/null 2>&1 || docker network create --subnet "$SUBNET" "$NET" >/dev/null
docker build -q -t "$TOOLS" "$HARNESS/tools" >/dev/null
# A container of another PostgreSQL image (an earlier pin) is replaced: its databases are the harness's own.
if [ "$(docker inspect -f '{{.Config.Image}}' "$PG" 2>/dev/null || true)" != "$PG_IMAGE" ]; then
  docker rm -f "$PG" >/dev/null 2>&1 || true
  docker run -d --name "$PG" --network "$NET" --ip "$PG_IP" --cpuset-cpus="$PG_CPUS" --shm-size=256m \
    -e POSTGRES_USER=bench -e POSTGRES_PASSWORD=bench "$PG_IMAGE" >/dev/null
fi
docker update --cpuset-cpus="$PG_CPUS" "$PG" >/dev/null   # a container of an earlier layout moves to this one
docker start "$PG" >/dev/null
for _ in $(seq 60); do sql postgres "SELECT 1" >/dev/null 2>&1 && break; sleep 1; done
for subject in $SUBJECTS; do
  db=$(db_of "$subject")
  [ -n "$(sql postgres "SELECT 1 FROM pg_database WHERE datname = '$db'")" ] || sql postgres "CREATE DATABASE $db" >/dev/null
done
log "setup ready: $PG_IMAGE on $PG_CPUS, tools image $TOOLS"
