#!/usr/bin/env bash
# Run one command on a fresh reference VM from a workstation, bring its output back, delete the VM.
# usage: remote.sh <project> <zone> <out-dir> -- <command run on the VM from the repository root>
# The command finds its output directory in BENCH_OUT. KEEP=1 keeps the VM; NAME names it.
# IAP=1 reaches the VM through Identity-Aware Proxy, for a network that allows SSH only from the IAP range.
# The command runs detached on the VM, so a dropped SSH connection does not stop it; the workstation
# polls it every minute. MAX_MINUTES (default 180) bounds the VM's life from its creation: past it, the
# output so far is copied back and the VM is deleted. A stop (INT, TERM, HUP) or a failure does the same: the
# output so far comes back first, then the VM is deleted.
# Runs from a committed state: the VM gets a clone of HEAD (from a git bundle), and the run records the
# commit. A clone, not an archive: build tools may read the repository (git rev-parse).
set -euo pipefail
PROJECT=${1:?project}; ZONE=${2:?zone}; OUT=${3:?out-dir}; shift 3
[ "${1:-}" = "--" ] && shift
[ $# -gt 0 ] || { echo "no command given after --" >&2; exit 1; }
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(git -C "$HERE" rev-parse --show-toplevel)
if [ -n "$(git -C "$ROOT" status --porcelain)" ] && [ "${ALLOW_DIRTY:-0}" != 1 ]; then
  echo "uncommitted changes: commit them (or ALLOW_DIRTY=1 for a run you will not keep)" >&2; exit 1
fi
NAME=${NAME:-bench-$(date +%Y%m%d-%H%M%S)}
DEADLINE=$(($(date +%s) + ${MAX_MINUTES:-180} * 60))
COMMIT=$(git -C "$ROOT" rev-parse HEAD)
TMP=$(mktemp -d)
SSH_FLAGS=(--project="$PROJECT" --zone="$ZONE")
[ "${IAP:-0}" = 1 ] && SSH_FLAGS+=(--tunnel-through-iap)
on_vm() { gcloud compute ssh "$NAME" "${SSH_FLAGS[@]}" --command="$1"; }
# fetch_out: copies the VM's output directory to $OUT. One archive, not one transfer per file: through IAP, a
# campaign's thousand files take more than 10 minutes. tar exits 1 when a file changes while it reads it: a run
# that is still writing (MAX_MINUTES, a stop) gives that.
created=0 fetched=0
fetch_out() {
  mkdir -p "$OUT"
  on_vm '[ -d ~/out ] || exit 0; tar czf ~/out.tgz -C ~/out . || [ $? = 1 ]' &&
    gcloud compute scp "${SSH_FLAGS[@]}" "$NAME:~/out.tgz" "$TMP/out.tgz" &&
    tar xzf "$TMP/out.tgz" -C "$OUT" && fetched=1
}
# cleanup: the output first, then the VM. On a stop or a failure before the end, it copies what the VM has.
cleanup() {
  trap '' INT TERM HUP
  if [ "$created" = 1 ] && [ "$fetched" = 0 ]; then
    echo "stopped before the end: copying the output so far from $NAME" >&2
    fetch_out || echo "could not copy the output of $NAME" >&2
  fi
  rm -rf "$TMP"
  if [ "${KEEP:-0}" = 1 ]; then echo "kept: $NAME"; else "$HERE/destroy.sh" "$PROJECT" "$ZONE" "$NAME" || true; fi
}
trap cleanup EXIT
trap 'exit 130' INT TERM HUP

# wait_ssh: 5 min at most. On failure, shows gcloud's last error: a network that allows SSH only from the
# IAP range refuses the VM's public address, and needs IAP=1.
wait_ssh() {
  local err
  for _ in $(seq 60); do err=$(on_vm true 2>&1 >/dev/null) && return 0; sleep 5; done
  printf 'no SSH on %s%s:\n%s\n' "$NAME" "$([ "${IAP:-0}" = 1 ] || echo ' (IAP=1 reaches it through IAP)')" "$err" >&2
  return 1
}

created=1 # set first: a create that fails after the VM exists still deletes it
"$HERE/create.sh" "$PROJECT" "$ZONE" "$NAME"
wait_ssh
git -C "$ROOT" bundle create -q "$TMP/bench.bundle" HEAD
gcloud compute scp "${SSH_FLAGS[@]}" "$TMP/bench.bundle" "$NAME:~/bench.bundle"
on_vm '(command -v git >/dev/null || (sudo apt-get update -q && sudo apt-get install -y -q git)) &&
  git -c advice.detachedHead=false clone -q ~/bench.bundle ~/bench'
on_vm 'sudo ~/bench/machines/gcp/tune.sh'
on_vm 'sudo reboot' || true
sleep 20
wait_ssh
on_vm 'mkdir -p ~/out && cd ~/out && sudo ~/bench/machines/gcp/tune.sh'
printf -v CMD '%q ' "$@"
cat >"$TMP/run.sh" <<RUN
#!/usr/bin/env bash
cd ~/bench && echo $COMMIT > ~/out/commit.txt
BENCH_OUT=~/out $CMD
echo \$? > ~/out/exit-status
RUN
gcloud compute scp "${SSH_FLAGS[@]}" "$TMP/run.sh" "$NAME:~/run.sh"
on_vm 'chmod +x ~/run.sh && (setsid nohup ~/run.sh > ~/out/run.log 2>&1 < /dev/null &)'
status=124
while [ "$(date +%s)" -lt "$DEADLINE" ]; do
  sleep 60
  done_status=$(on_vm 'cat ~/out/exit-status 2>/dev/null || true' 2>/dev/null || true)
  if [ -n "$done_status" ]; then status=$done_status; break; fi
  on_vm 'tail -n 1 ~/out/run.log' 2>/dev/null || true
done
[ "$status" = 124 ] && echo "MAX_MINUTES reached: copying the output so far and deleting $NAME" >&2
fetch_out
echo "output in $OUT (command exit $status)"
exit "$status"
