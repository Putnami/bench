#!/usr/bin/env bash
# Prepare what every pass shares: the network, the tools image and the Chromium image. Idempotent.
source "$(dirname "$0")/lib.sh"
docker network inspect "$NET" >/dev/null 2>&1 || docker network create --subnet "$SUBNET" "$NET" >/dev/null
docker build -q -t "$TOOLS" "$HARNESS/tools" >/dev/null
docker build -q -t "$BROWSER" "$HARNESS/browser" >/dev/null
log "setup ready: network $NET, images $TOOLS and $BROWSER"
