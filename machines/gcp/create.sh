#!/usr/bin/env bash
# Create the reference VM: c4-highcpu-32, one thread per core, all-core turbo frequency fixed.
# usage: create.sh <project> <zone> <name>
# MACHINE overrides the type; SPOT=1 asks for a Spot VM (partial updates only: it may be preempted).
# IMAGE is the exact system image, a campaign's definition (METHOD.md, section 5): every VM of a campaign boots the
# same image, whenever it is created. IMAGE_FAMILY=<family> takes the newest image of that family instead, such as
# ubuntu-2404-lts-amd64: for developing the harness, never for a campaign.
set -euo pipefail
PROJECT=${1:?project}; ZONE=${2:?zone}; NAME=${3:?name}
args=(
  --project="$PROJECT" --zone="$ZONE"
  --machine-type="${MACHINE:-c4-highcpu-32}"
  --threads-per-core=1
  --turbo-mode=ALL_CORE_MAX
  --image-project=ubuntu-os-cloud
  --boot-disk-size=100GB --boot-disk-type=hyperdisk-balanced
  --labels=purpose=bench
)
if [ -n "${IMAGE_FAMILY:-}" ]; then
  args+=(--image-family="$IMAGE_FAMILY")
else
  args+=(--image="${IMAGE:-ubuntu-2404-noble-amd64-v20261210}")
fi
if [ "${SPOT:-0}" = 1 ]; then
  args+=(--provisioning-model=SPOT --instance-termination-action=DELETE)
fi
gcloud compute instances create "$NAME" "${args[@]}"
