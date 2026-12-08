#!/usr/bin/env bash
# Tune the reference VM. Runs on the VM as root, twice: the first run installs and sets the kernel
# command line, then asks for a reboot; the second run checks the isolation and writes machine.txt.
# SERVICE_CPUS (default 2-5) are kept for the service under test: no timer tick (nohz_full), no RCU
# callbacks, no interrupts, and no systemd service runs there; HOUSE_CPUS (default 0-1) keep the
# system, Docker and interrupts. No isolcpus: it takes the cores out of load balancing, so a service
# given several of them (--cpuset-cpus=2-5) would keep all its threads on one core. MACHINE_TXT sets where the description goes (default ./machine.txt).
set -euo pipefail
SERVICE_CPUS=${SERVICE_CPUS:-2-5}
HOUSE_CPUS=${HOUSE_CPUS:-0-1}
MACHINE_TXT=${MACHINE_TXT:-machine.txt}
[ "$(id -u)" = 0 ] || { echo "run as root" >&2; exit 1; }

if ! grep -q "nohz_full=$SERVICE_CPUS" /proc/cmdline; then
  export DEBIAN_FRONTEND=noninteractive
  for unit in unattended-upgrades.service apt-daily.timer apt-daily-upgrade.timer snapd.service snapd.socket irqbalance.service; do
    systemctl disable --now "$unit" >/dev/null 2>&1 || true
  done
  apt-get update -q
  apt-get install -y -q docker.io docker-buildx postgresql-client jq python3 git curl ca-certificates
  mkdir -p /etc/systemd/system.conf.d
  printf '[Manager]\nCPUAffinity=%s\n' "$HOUSE_CPUS" > /etc/systemd/system.conf.d/bench.conf
  # The harness runs as the login user: let it use Docker from its next session.
  if [ -n "${SUDO_USER:-}" ]; then usermod -aG docker "$SUDO_USER"; fi
  mkdir -p /etc/default/grub.d
  cat > /etc/default/grub.d/99-bench.cfg <<CFG
GRUB_CMDLINE_LINUX_DEFAULT="\$GRUB_CMDLINE_LINUX_DEFAULT nohz_full=$SERVICE_CPUS rcu_nocbs=$SERVICE_CPUS irqaffinity=$HOUSE_CPUS"
CFG
  update-grub
  echo "reboot-required"
  exit 0
fi

nohz=$(cat /sys/devices/system/cpu/nohz_full)
[ "$nohz" = "$SERVICE_CPUS" ] || { echo "nohz_full cores are '$nohz', expected '$SERVICE_CPUS'" >&2; exit 1; }
systemctl is-active --quiet docker || systemctl start docker
{
  echo "## lscpu"; lscpu
  echo "## cmdline"; cat /proc/cmdline
  echo "## nohz_full"; echo "$nohz"
  echo "## kernel"; uname -a
  echo "## os"; cat /etc/os-release
  echo "## docker"; docker version --format '{{.Server.Version}}'
  echo "## thp"; cat /sys/kernel/mm/transparent_hugepage/enabled
} > "$MACHINE_TXT"
echo "tuned: service cores $SERVICE_CPUS, house cores $HOUSE_CPUS; description in $MACHINE_TXT"
