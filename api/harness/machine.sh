#!/usr/bin/env bash
# Describe the machine and the harness for the manifest: $OUT/machine.json, and $OUT/machine.txt when
# the machine's tuning has not written it.
source "$(dirname "$0")/lib.sh"
meta() { curl -sf -m 2 -H 'Metadata-Flavor: Google' "http://metadata.google.internal/computeMetadata/v1/instance/$1" 2>/dev/null || true; }
if [ ! -s "$OUT/machine.txt" ]; then
  { echo "## lscpu"; lscpu 2>/dev/null || sysctl -n machdep.cpu.brand_string
    echo "## cmdline"; cat /proc/cmdline 2>/dev/null || true
    echo "## kernel"; uname -a
    echo "## docker"; docker version --format '{{.Server.Version}}'; } >"$OUT/machine.txt"
fi
commit=$(cat "$OUT/commit.txt" 2>/dev/null || git -C "$ROOT" rev-parse HEAD 2>/dev/null || echo unknown)
python3 - "$OUT/machine.json" <<PY
import json, subprocess, sys
def sh(cmd):
    try: return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.strip()
    except Exception: return ""
model = sh("lscpu | sed -n 's/^Model name: *//p'") or sh("sysctl -n machdep.cpu.brand_string")
json.dump({
    "harness_commit": "$commit",
    "zone": "$(meta zone)".rsplit("/", 1)[-1] or None,
    "machine_type": "$(meta machine-type)".rsplit("/", 1)[-1] or None,
    # The system image the VM booted, pinned by name in machines/gcp/create.sh.
    "system_image": "$(meta image)".rsplit("/", 1)[-1] or None,
    "cpu_model": model,
    "kernel": sh("uname -r"),
    "cmdline": sh("cat /proc/cmdline"),
    "isolated": sh("cat /sys/devices/system/cpu/isolated"),
    "nohz_full": sh("cat /sys/devices/system/cpu/nohz_full"),
    "docker": sh("docker version --format '{{.Server.Version}}'"),
    # The Docker packages, pinned in machines/gcp/tune.sh (empty off Debian and Ubuntu).
    "docker_packages": sh("dpkg-query -W -f '\${Package}=\${Version} ' docker.io docker-buildx containerd runc 2>/dev/null"),
    # The kernel and CPUs the containers run on: the host's on Linux, the Docker VM's on Docker Desktop.
    "docker_host": sh("docker info --format '{{.OperatingSystem}}, kernel {{.KernelVersion}}, {{.NCPU}} CPUs, {{.MemTotal}} bytes'"),
    "postgres_image": "$PG_IMAGE",
    "cores": {"service": "$SVC_CPU", "service_all": "$SVC_CPUS", "generator": "$GEN_CPUS", "postgres": "$PG_CPUS", "probes": "$PROBE_CPUS"},
    "load": {"wrk_threads": $WRK_THREADS, "wrk_connections": $WRK_CONNS, "wrk_timeout_s": $WRK_TIMEOUT_S, "warmup_s": $WARMUP_S, "measure_s": $MEASURE_S, "rate_s": $RATE_S, "generator_max": $GEN_MAX},
}, open(sys.argv[1], "w"), indent=1)
PY
