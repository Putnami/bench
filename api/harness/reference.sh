#!/usr/bin/env bash
# The reference campaign on several VMs (METHOD.md, section 5), from a workstation: one VM per round, round K
# on VM K, every scenario, at the fixed rates of rates.json. Then merge.py merges their output and results.py
# writes the campaign. Each VM runs its own A/A test; merge.py refuses a VM whose test failed. remote.sh
# creates each VM, copies its output back and deletes it. Runs from a committed state, as remote.sh does.
# usage: reference.sh <project> <zone> <campaign-dir> [<rounds>] [-- <campaign.sh options>]
# Writes <campaign-dir>/vms/r<round>/ (one VM's output) and .log, then the merged campaign in <campaign-dir>.
# MAX_MINUTES (default 300) bounds the life of each VM. IAP=1 as in remote.sh. PREFIX (default bench) starts
# each VM's name, <prefix>-<campaign>-r<round>: two campaigns in one project keep their VMs apart by name.
set -euo pipefail
PROJECT=${1:?project}; ZONE=${2:?zone}; DIR=${3:?campaign-dir}; shift 3
ROUNDS=5; if [ $# -gt 0 ] && [ "$1" != "--" ]; then ROUNDS=$1; shift; fi
[ "${1:-}" = "--" ] && shift
OPTIONS=("$@")
HERE=$(cd "$(dirname "$0")" && pwd)
BENCH=$(cd "$HERE/../.." && pwd)
ROOT=$(git -C "$HERE" rev-parse --show-toplevel)
CAMPAIGN=$(basename "$DIR")
mkdir -p "$DIR/vms"
DIR=$(cd "$DIR" && pwd)
log() { printf '%s %s\n' "$(date -u +%H:%M:%S)" "$*" >&2; }
[ -f "$HERE/rates.json" ] || { log "no $HERE/rates.json: set the fixed rates first (rates.py)"; exit 1; }

# One VM per round, all at once. Fails if one fails. remote.sh runs the command from the repository root.
pids=() failed=0
for round in $(seq "$ROUNDS"); do
  name=$(printf '%s-%s-r%s' "${PREFIX:-bench}" "$CAMPAIGN" "$round" | tr '[:upper:]_.' '[:lower:]--' | cut -c1-63)
  log "round $round: $name"
  (cd "$ROOT" && NAME=$name MAX_MINUTES=${MAX_MINUTES:-300} "$BENCH/machines/gcp/remote.sh" "$PROJECT" "$ZONE" "$DIR/vms/r$round" -- \
    "${HERE#"$ROOT"/}/campaign.sh" --first-round "$round" --rounds 1 ${OPTIONS[@]+"${OPTIONS[@]}"}) >"$DIR/vms/r$round.log" 2>&1 &
  pids+=($!)
done
for pid in "${pids[@]}"; do wait "$pid" || failed=$((failed + 1)); done
[ "$failed" = 0 ] || { log "$failed VMs failed, see $DIR/vms/r*.log"; exit 1; }
python3 "$HERE/merge.py" "$DIR"
CAMPAIGN=$CAMPAIGN python3 "$HERE/results.py" "$DIR"
log "reference campaign done: $DIR"
