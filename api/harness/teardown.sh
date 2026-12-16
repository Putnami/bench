#!/usr/bin/env bash
# Remove the harness's containers and network. Images stay.
source "$(dirname "$0")/lib.sh"
docker rm -f "$SVC" api-poll "$OTLP" "$PG" >/dev/null 2>&1 || true
docker network rm "$NET" >/dev/null 2>&1 || true
