# Reference machine: Google Cloud C4

A `c4-highcpu-32` virtual machine with one thread per core and a fixed all-core turbo frequency, created for a campaign and destroyed after it. Everything runs from a workstation with `gcloud`; the workstation only drives the machine, so its own load does not matter.

## Reference zone

| Item | Value |
|---|---|
| Zone | `us-central1-a`: the cheapest region that offers `c4-highcpu-32`, and a zone of it that lists the type |
| CPU model | `INTEL(R) XEON(R) PLATINUM 8581C CPU @ 2.30GHz` (Emerald Rapids), as `lscpu` reads it on the VM |
| Kernel | `7.0.0-1018-gcp` (Ubuntu 24.04 image of December 2026) |

A campaign records the zone and the CPU model in its manifest. Another zone may give another CPU model: that is another campaign.

## Why this machine

- **C4** is the Compute Engine series that can hold its cores at the all-core turbo frequency (`--turbo-mode=ALL_CORE_MAX`): no frequency drift between rounds. C4D and C4A do not offer that setting.
- **One thread per core** (`--threads-per-core=1`): the 32 vCPUs of the type become 16 physical cores, none sharing its core with another vCPU. The price is that of the 32 vCPUs.
- **32 vCPUs** take a larger share of the host than a small type, so fewer neighbors, and give the 16 cores the core layout of `METHOD.md` needs.

If the A/A test fails twice on fresh VMs, use one of the series' bare-metal machine types (the `-metal` types), with the same scripts.

## Prerequisites

- `gcloud`, signed in, with a project used only for benchmarks, the Compute Engine API enabled, and a quota of at least 32 C4 vCPUs in the chosen region.

## One command

From the repository root, at a committed state (the run records the commit):

```bash
machines/gcp/remote.sh <project> <zone> out/<run> -- <command run on the VM from the repository root>
```

The reference campaign of `web` runs each round on its own VM, then merges them: `IAP=1 web/harness/reference.sh <project> us-central1-a out/<campaign>` ([web/harness/README.md](../web/harness/README.md)).

`remote.sh` creates the VM, copies the repository's committed tree to it, tunes it (with one reboot), runs the command with `BENCH_OUT` pointing to an output directory, copies that directory back to `out/<run>`, and deletes the VM, even when the command fails. The command runs detached on the VM, so a dropped SSH connection does not stop it; the workstation polls it every minute. `MAX_MINUTES` (default 180) bounds the VM's life: past it, the output so far comes back and the VM is deleted. `KEEP=1` keeps the VM for inspection; delete it afterwards with `destroy.sh`. `IAP=1` connects through Identity-Aware Proxy, for a network whose firewall allows SSH only from the IAP range (`35.235.240.0/20`).

## Step by step

1. **Create.** `machines/gcp/create.sh <project> <zone> <name>`. `MACHINE` overrides the type, `SPOT=1` asks for a Spot VM (cheaper, may be preempted: for partial updates only).
2. **Copy the repository.** A clone of `HEAD` on the VM, under `~/bench`, from a `git bundle`: build tools may read the repository (`putnami package` runs `git rev-parse`).
3. **Tune.** `sudo ~/bench/machines/gcp/tune.sh` installs Docker and the clients, turns off what wakes up on its own (unattended upgrades, snapd, irqbalance), keeps systemd's services on cores 0-1, lets the login user run Docker, and keeps the timer tick, RCU callbacks and interrupts off the service cores 2-5. It asks for a reboot; run it again after the reboot: it checks the kernel command line and writes `machine.txt`.
4. **A/A test**, then the campaign: the category's harness (see its `SPEC.md`).
5. **Collect** `BENCH_OUT` from the VM.
6. **Destroy.** `machines/gcp/destroy.sh <project> <zone> <name>`.

## What the tuning sets

| Setting | Value |
|---|---|
| Kernel command line | `nohz_full=2-5 rcu_nocbs=2-5 irqaffinity=0-1` |
| systemd services | `CPUAffinity=0-1` |
| Off | `unattended-upgrades`, `apt-daily` timers, `snapd`, `irqbalance` |
| Installed | `docker.io`, `docker-buildx`, `postgresql-client`, `jq`, `python3`, `git`, `curl` |

`SERVICE_CPUS` and `HOUSE_CPUS` change the two core sets.

The tuning does not use `isolcpus`: it takes the cores out of load balancing, so a service given cores 2-5 runs all its threads on core 2. With it, four busy threads on `--cpuset-cpus=2-5` keep core 2 at 100 % and leave 3-5 idle. Docker's `--cpuset-cpus` keeps other containers off the service cores, and `CPUAffinity=0-1` keeps systemd's services off them.
