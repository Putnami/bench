#!/usr/bin/env bash
# Check how the scheduler spreads a multi-threaded service over the four service cores: four busy
# threads in a container on $SVC_CPUS, first without a quota, then with --cpus=1. Prints the share of
# each core. Without a quota the four should take a core each; with --cpus=1 they share one CPU of time
# spread over the four cores. With isolcpus, the kernel does not balance them and they stay on one core.
# usage: isolation.sh   Writes $OUT/isolation.txt.
source "$(dirname "$0")/lib.sh"
busy='for i in 1 2 3 4; do (while :; do :; done) & done; sleep 6; kill $(jobs -p)'
run() {
  docker run -d --name web-iso --cpuset-cpus="$SVC_CPUS" "$@" "$TOOLS" sh -c "$busy" >/dev/null
  sleep 1
  stat=$(cpu_stat; sleep 4; echo ---; cpu_stat)
  docker rm -f web-iso >/dev/null
  python3 - "$stat" <<'PY'
import sys
def parse(text):
    return {l.split()[0]: [int(x) for x in l.split()[1:]] for l in text.strip().splitlines()}
before, after = sys.argv[1].split("---")
a, b = parse(before), parse(after)
for cpu in sorted(a, key=lambda c: int(c[3:])):
    total = sum(b[cpu]) - sum(a[cpu]); idle = (b[cpu][3] + b[cpu][4]) - (a[cpu][3] + a[cpu][4])
    busy = 1 - idle / total if total else 0
    if busy > 0.05: print(f"  {cpu}: {busy:.0%} busy")
PY
}
# The host's per-core counters. A host with no /proc/stat (macOS with Docker Desktop) reads the Docker
# VM's through the tools image: a container's /proc/stat is its kernel's, for every container.
cpu_stat() { if [ -r /proc/stat ]; then grep '^cpu[0-9]' /proc/stat; else tools grep '^cpu[0-9]' /proc/stat; fi; }
kernel_file() { if [ -r "$1" ]; then cat "$1"; elif [ -r /proc/stat ]; then echo unknown; else tools cat "$1" 2>/dev/null || echo unknown; fi; }
{
  echo "isolated: $(kernel_file /sys/devices/system/cpu/isolated)"
  echo "nohz_full: $(kernel_file /sys/devices/system/cpu/nohz_full)"
  echo "four busy threads, --cpuset-cpus=$SVC_CPUS:"; run
  echo "four busy threads, --cpuset-cpus=$SVC_CPUS --cpus=1:"; run --cpus=1
} | tee "$OUT/isolation.txt" >&2
