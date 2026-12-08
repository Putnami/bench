#!/usr/bin/env bash
# Delete the reference VM and its boot disk.
# usage: destroy.sh <project> <zone> <name>
set -euo pipefail
PROJECT=${1:?project}; ZONE=${2:?zone}; NAME=${3:?name}
gcloud compute instances delete "$NAME" --project="$PROJECT" --zone="$ZONE" --delete-disks=all --quiet
