#!/usr/bin/env bash
# Run the api category: machine record, setup, isolation check, image builds, the A/A test, then rounds of every
# subject and profile with the order rotated by one each round, then the results.
# usage: campaign.sh [--rounds N] [--first-round K] [--rounds-of "<scenario>=<n> ..."] [--starts N] [--aa N]
#                    [--scenarios "..."] [--rates <file>] [--cells "<subject>/<profile> ..."]
# Defaults are the reference campaign's (api/SPEC.md, "Scenarios"): 5 rounds; runtime, runtime-quota and startup
# in every round, fixed-rate in the first 3, features and conformance in the first (--rounds-of); 4 starts per
# round, so 20 in 5 rounds; 10 A/A passes; the fixed rates of rates.json (--rates). fixed-rate runs the profiles
# of the tables of api/SPEC.md, "Pairs" (lib.sh in_pairs), at the same rates for every subject: a campaign
# without its rates file stops.
# --first-round numbers the rounds from K, with the order of round K: a campaign on several VMs (reference.sh)
# runs round K on its own VM. A scenario runs in round K when K is at most its --rounds-of.
# SUBJECTS picks subjects, each with every profile; --cells picks subjects and profiles instead (a partial update
# or a smoke), and builds only their subjects. Every pass's wall time goes to $OUT/passes.csv; a failed pass is
# recorded and the campaign goes on.
source "$(dirname "$0")/lib.sh"
rounds=5 first=1 starts=4 aa=10 rates=$HARNESS/rates.json cells_arg=""
scenarios="runtime runtime-quota startup features conformance fixed-rate"
rounds_of="runtime=5 runtime-quota=5 startup=5 fixed-rate=3 features=1 conformance=1"
while [ $# -gt 0 ]; do
  case $1 in
    --rounds) rounds=$2; shift 2 ;;
    --first-round) first=$2; shift 2 ;;
    --rounds-of) rounds_of=$2; shift 2 ;;
    --rates) rates=$2; shift 2 ;;
    --starts) starts=$2; shift 2 ;;
    --aa) aa=$2; shift 2 ;;
    --scenarios) scenarios=$2; shift 2 ;;
    --cells) cells_arg=$2; shift 2 ;;
    *) echo "unknown option $1" >&2; exit 1 ;;
  esac
done
PASSES=$OUT/passes.csv
[ -f "$PASSES" ] || echo "kind,subject,profile,condition,round,started_at,seconds,exit" >"$PASSES"

# pass <kind> <subject> <profile> <condition> <round> <command...>
pass() {
  local kind=$1 subject=$2 profile=$3 condition=$4 round=$5; shift 5
  local t0 status=0; t0=$(date +%s)
  "$@" || status=$?
  echo "$kind,$subject,$profile,$condition,$round,$(date -u -d "@$t0" +%FT%TZ 2>/dev/null || date -u -r "$t0" +%FT%TZ),$(($(date +%s) - t0)),$status" >>"$PASSES"
  [ $status = 0 ] || log "FAILED: $kind $subject/$profile $condition r$round (exit $status)"
  return 0
}
has() { case " $scenarios " in *" $1 "*) return 0 ;; esac; return 1; }
# in_round <scenario> <round>: the scenario is in the campaign and runs in that round (--rounds-of).
in_round() {
  local kv limit=0
  has "$1" || return 1
  for kv in $rounds_of; do [ "${kv%%=*}" = "$1" ] && limit=${kv#*=}; done
  [ "$2" -le "$limit" ]
}

if has fixed-rate; then
  [ -f "$rates" ] || { echo "no fixed rates in $rates: compute them with rates.py from a campaign's runtime passes" >&2; exit 1; }
  cp "$rates" "$OUT/rates.json"
fi
cells=()
if [ -n "$cells_arg" ]; then
  for cell in $cells_arg; do
    case " $(profiles_of "${cell%/*}") " in *" ${cell#*/} "*) ;; *) echo "unknown cell $cell" >&2; exit 1 ;; esac
    cells+=("$cell")
  done
  SUBJECTS=$(printf '%s\n' "${cells[@]%/*}" | awk '!seen[$0]++' | xargs)
  export SUBJECTS
else
  for subject in $SUBJECTS; do for profile in $(profiles_of "$subject"); do cells+=("$subject/$profile"); done; done
fi
log "campaign: rounds=$rounds first-round=$first rounds-of='$rounds_of' starts=$starts aa=$aa scenarios='$scenarios' cells='${cells[*]}'"
"$HARNESS/machine.sh"
pass setup - - - - "$HARNESS/setup.sh"
pass isolation - - - - "$HARNESS/isolation.sh"
for subject in $SUBJECTS; do pass build "$subject" - - - "$HARNESS/build.sh" "$subject"; done
[ "$aa" -gt 0 ] && pass aa bun default pinned - "$HARNESS/aa.sh" "$aa"

n=${#cells[@]}
for round in $(seq "$first" $((first + rounds - 1))); do
  for k in $(seq 0 $((n - 1))); do
    cell=${cells[$(((k + round - 1) % n))]}; subject=${cell%/*}; profile=${cell#*/}
    in_round runtime "$round" && pass runtime "$subject" "$profile" pinned "$round" "$HARNESS/runtime.sh" "$subject" "$profile" pinned "$round"
    in_round runtime-quota "$round" && pass runtime "$subject" "$profile" quota "$round" "$HARNESS/runtime.sh" "$subject" "$profile" quota "$round"
    in_round fixed-rate "$round" && in_pairs "$subject" "$profile" &&
      pass fixed-rate "$subject" "$profile" pinned "$round" "$HARNESS/fixedrate.sh" "$subject" "$profile" "$round"
    in_round startup "$round" && pass startup "$subject" "$profile" pinned "$round" "$HARNESS/startup.sh" "$subject" "$profile" "$round" "$starts"
    in_round features "$round" && pass features "$subject" "$profile" pinned "$round" "$HARNESS/features.sh" "$subject" "$profile"
    in_round conformance "$round" && pass conformance "$subject" "$profile" pinned "$round" "$HARNESS/conformance.sh" "$subject" "$profile"
  done
done
python3 "$HARNESS/results.py" "$OUT"
log "campaign done: $OUT"
