#!/usr/bin/env bash
# Run the web category: machine record, setup, isolation check, image builds, parity, the A/A test,
# then rounds of every subject and profile with the order rotated by one each round, then the results.
# usage: campaign.sh [--rounds N] [--first-round K] [--rounds-of "<scenario>=<n> ..."] [--starts N] [--aa N]
#                    [--loads N] [--scenarios "..."] [--rates <file>] [--runtime bun]
# Defaults are the reference campaign's (web/SPEC.md, "Scenarios"): 5 rounds; runtime, runtime-quota and
# startup in every round, timing, browser, cache-behavior and fixed-rate in the first 3 (--rounds-of); 4 starts
# per round, so 20 in 5 rounds; 10 A/A passes; 10 browser loads; the fixed rates of rates.json (--rates).
# Each cell (subject and profile) runs its compared profile (lib.sh compared_of) on every page and in every
# scenario. Its other profiles run runtime on the representative pages (sample_of), and cache-behavior once,
# in round 1. runtime-quota runs the anchors only, on the pages of quota_of.
# --first-round numbers the rounds from K, with the order of round K: a campaign on several VMs
# (reference.sh) runs round K on its own VM. A scenario runs in round K when K is at most its --rounds-of.
# --runtime bun runs a campaign on one shared runtime, Bun (METHOD.md, section 2): every subject on Bun, the Bun
# variant of each subject on Node.js (lib.sh, BUN_SUBJECTS); the machine record names the campaign's runtimes.
# SUBJECTS and PARTS pick subjects and parts; CELLS ("<subject>/<profile> ...") picks the cells measured
# after parity, which still checks every profile. Every pass's wall time goes to $OUT/passes.csv; a failed
# pass is recorded and the campaign goes on. A subject that fails its build or parity is not measured.
source "$(dirname "$0")/lib.sh"
rounds=5 first=1 rates=$RATES starts=4 aa=10 loads=10
scenarios="runtime runtime-quota timing browser cache-behavior startup fixed-rate"
rounds_of="runtime=5 runtime-quota=5 startup=5 timing=3 browser=3 cache-behavior=3 fixed-rate=3"
while [ $# -gt 0 ]; do
  case $1 in
    --rounds) rounds=$2; shift 2 ;;
    --first-round) first=$2; shift 2 ;;
    --rounds-of) rounds_of=$2; shift 2 ;;
    --rates) rates=$2; shift 2 ;;
    --starts) starts=$2; shift 2 ;;
    --aa) aa=$2; shift 2 ;;
    --loads) loads=$2; shift 2 ;;
    --scenarios) scenarios=$2; shift 2 ;;
    --runtime)
      case $2 in bun) SUBJECTS=$BUN_SUBJECTS; export CAMPAIGN_RUNTIME=bun ;; *) echo "no campaign on runtime $2: bun only" >&2; exit 1 ;; esac
      shift 2 ;;
    *) echo "unknown option $1" >&2; exit 1 ;;
  esac
done
export LOADS=$loads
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

log "campaign: rounds=$rounds first-round=$first rounds-of='$rounds_of' starts=$starts aa=$aa loads=$loads scenarios='$scenarios' subjects='$SUBJECTS' parts='$PARTS'"
has fixed-rate && cp "$rates" "$OUT/rates.json"
"$HARNESS/machine.sh"
pass setup - - - - "$HARNESS/setup.sh"
pass isolation - - - - "$HARNESS/isolation.sh"
unbuilt=""
for subject in $SUBJECTS; do
  pass build "$subject" - - - "$HARNESS/build.sh" "$subject"
  [ "$(tail -n 1 "$PASSES" | cut -d, -f8)" = 0 ] || unbuilt="$unbuilt $subject"
done
[ "$aa" -gt 0 ] && pass aa react-floor default pinned - "$HARNESS/aa.sh" "$aa"
"$HARNESS/setup.sh"   # a failed build may have removed part of the setup

cells=()
for subject in $SUBJECTS; do
  [ -n "$(parts_of "$subject")" ] || continue
  case " $unbuilt " in *" $subject "*) log "$subject failed its build: not measured"; continue ;; esac
  if "$HARNESS/parity.sh" "$subject"; then
    for profile in $(profiles_of "$subject"); do
      case " ${CELLS:-$subject/$profile} " in *" $subject/$profile "*) cells+=("$subject/$profile") ;; esac
    done
  else
    log "$subject failed parity: not measured"
    echo "parity,$subject,-,-,-,$(date -u +%FT%TZ),0,1" >>"$PASSES"
  fi
done
n=${#cells[@]}
[ "$n" -gt 0 ] || { log "no subject passed parity"; exit 1; }

for round in $(seq "$first" $((first + rounds - 1))); do
  for k in $(seq 0 $((n - 1))); do
    cell=${cells[$(((k + round - 1) % n))]}; subject=${cell%/*}; profile=${cell#*/}
    if [ "$profile" = "$(compared_of "$subject")" ]; then
      for part in $(parts_of "$subject"); do
        in_round runtime "$round" && pass runtime "$subject" "$profile" pinned "$round" "$HARNESS/runtime.sh" "$subject" "$profile" "$part" pinned "$round"
        case " $ANCHORS " in *" $subject "*)
          [ -n "$(quota_of "$part")" ] && in_round runtime-quota "$round" &&
            pass runtime "$subject" "$profile" quota "$round" env PAGES="$(quota_of "$part")" "$HARNESS/runtime.sh" "$subject" "$profile" "$part" quota "$round" ;;
        esac
        in_round timing "$round" && pass timing "$subject" "$profile" - "$round" "$HARNESS/timing.sh" "$subject" "$profile" "$part" "$round"
        in_round fixed-rate "$round" && pass fixed-rate "$subject" "$profile" pinned "$round" "$HARNESS/fixedrate.sh" "$subject" "$profile" "$part" "$round"
      done
      in_round browser "$round" && pass browser "$subject" "$profile" - "$round" "$HARNESS/browser.sh" "$subject" "$profile" "$round"
      case " $(parts_of "$subject") " in *" cache "*)
        in_round cache-behavior "$round" && pass cache-behavior "$subject" "$profile" - "$round" "$HARNESS/cache.sh" "$subject" "$profile" "$round" ;;
      esac
      in_round startup "$round" && pass startup "$subject" "$profile" - "$round" "$HARNESS/startup.sh" "$subject" "$profile" "$round" "$starts"
    else
      for part in $(parts_of "$subject"); do
        in_round runtime "$round" &&
          pass runtime "$subject" "$profile" pinned "$round" env PAGES="$(sample_of "$part")" "$HARNESS/runtime.sh" "$subject" "$profile" "$part" pinned "$round"
      done
      case " $(parts_of "$subject") " in *" cache "*)
        [ "$round" = 1 ] && has cache-behavior && pass cache-behavior "$subject" "$profile" - "$round" "$HARNESS/cache.sh" "$subject" "$profile" "$round" ;;
      esac
    fi
  done
done

python3 "$HARNESS/results.py" "$OUT"
log "campaign done: $OUT"
