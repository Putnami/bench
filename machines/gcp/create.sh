#!/usr/bin/env bash
# Create the reference VM: c4-highcpu-32, one thread per core, all-core turbo frequency fixed.
# usage: create.sh <project> <zone> <name>
# MACHINE overrides the type; SPOT=1 asks for a Spot VM (partial updates only: it may be preempted).
set -euo pipefail
PROJECT=${1:?project}; ZONE=${2:?zone}; NAME=${3:?name}
args=(
  --project="$PROJECT" --zone="$ZONE"
  --machine-type="${MACHINE:-c4-highcpu-32}"
  --threads-per-core=1
  --turbo-mode=ALL_CORE_MAX
  --image-family="${IMAGE_FAMILY:-ubuntu-2404-lts-amd64}" --image-project=ubuntu-os-cloud
  --boot-disk-size=100GB --boot-disk-type=hyperdisk-balanced
  --labels=purpose=bench
)
if [ "${SPOT:-0}" = 1 ]; then
  args+=(--provisioning-model=SPOT --instance-termination-action=DELETE)
fi
gcloud compute instances create "$NAME" "${args[@]}"
