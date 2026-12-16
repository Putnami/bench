#!/usr/bin/env bash
# The conformance checks of api/harness/checks/conformance.py on one subject and profile, the service pinned to
# one core: suite base (the endpoints of api/SPEC.md, POST /tasks/check on the measured fixture) and suite
# titles (a title's length in Unicode code points). Every subject must pass both, whatever its profile.
# usage: conformance.sh <subject> <profile> [<dir>]   Writes <dir>/conformance.json; exits 1 when a check fails.
# CONFORMANCE_SUITES (base,titles) picks the suites.
source "$(dirname "$0")/lib.sh"
subject=$1 profile=$2
dir=${3:-$OUT/raw/$subject/$profile/conformance/r1}
suites=${CONFORMANCE_SUITES:-base,titles}
mkdir -p "$dir"
svc_start "$subject" "$profile" pinned
trap 'svc_stop "$dir/service.log"' EXIT
svc_wait
tools python3 /checks/conformance.py "$SVC_IP" 8080 "$suites" >"$dir/conformance.json"
python3 - "$dir/conformance.json" "$subject/$profile" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
failed = [c for c in d["checks"] if not c["ok"]]
print(f"conformance {sys.argv[2]} {','.join(d['suites'])}: {d['passed']} passed, {d['failed']} failed", file=sys.stderr)
for c in failed:
    print(f"  FAILED {c['name']}: {c['detail']}", file=sys.stderr)
sys.exit(1 if failed else 0)
PY
