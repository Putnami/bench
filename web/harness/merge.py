"""Merge the outputs of a campaign run on several VMs (reference.sh) into one campaign directory.

usage: merge.py <campaign-dir>
Reads <campaign-dir>/vms/<vm>/, each the output of one VM (remote.sh), and writes into <campaign-dir>
what results.py reads: raw/ (the union: each VM ran its own rounds, so no file comes from two VMs),
images/ and machine.json (from the first VM), parity/ (a subject passes if it passed on every VM),
passes.csv (every VM's passes, with a vm column), rates.json (the fixed rates every VM ran) and vms.json
(each VM's machine, exit and A/A test).
Refuses, and writes nothing, if a VM's run did not exit 0, if its A/A test failed, if two VMs differ in
the campaign's definition (METHOD.md, section 5) or in their fixed rates, or if a file of raw/ comes from two VMs.
"""
import csv
import glob
import json
import os
import shutil
import sys

OUT = sys.argv[1]
# The machine record's fields that define a campaign (METHOD.md, section 5). The kernel command line
# differs between VMs by its root partition, so its isolation settings are compared instead.
DEFINITION = ("machine_type", "cpu_model", "kernel", "nohz_full", "isolated", "docker", "cores", "load", "runtimes")


def load(path):
    with open(path) as f:
        return json.load(f)


def read(path):
    return open(path).read().strip() if os.path.exists(path) else None


vms = sorted(d for d in glob.glob(f"{OUT}/vms/*") if os.path.isdir(d))
if not vms:
    sys.exit(f"no VM output under {OUT}/vms")
problems, records, raw_files = [], [], {}
first = None
for vm in vms:
    name = os.path.basename(vm)
    for path in glob.glob(f"{vm}/raw/**/*", recursive=True):
        if os.path.isfile(path):
            rel = os.path.relpath(path, vm)
            if rel in raw_files:
                problems.append(f"{rel} comes from {raw_files[rel]} and {name}")
            raw_files[rel] = name
    machine = load(f"{vm}/machine.json") if os.path.exists(f"{vm}/machine.json") else None
    aa = load(f"{vm}/aa.json") if os.path.exists(f"{vm}/aa.json") else None
    status, commit = read(f"{vm}/exit-status"), read(f"{vm}/commit.txt")
    if status != "0":
        problems.append(f"{name}: the run exited {status}")
    if aa is None:
        problems.append(f"{name}: no aa.json")
    elif not aa.get("passed"):
        problems.append(f"{name}: the A/A test failed, gap {aa.get('gap')}")
    if machine is None:
        problems.append(f"{name}: no machine.json")
        continue
    run_dirs = glob.glob(f"{vm}/raw/*/*/*/r*/")
    records.append({"vm": name, "commit": commit, "exit": status,
                    "rounds": sorted({p.split("/")[-2] for p in run_dirs}),
                    "scenarios": sorted({p.split("/")[-3] for p in run_dirs}),
                    **{k: machine.get(k) for k in ("zone", "machine_type", "cpu_model", "kernel", "docker")},
                    "aa": aa})
    if first is None:
        first = (name, machine, commit)
        continue
    for k in DEFINITION:
        if machine.get(k) != first[1].get(k):
            problems.append(f"{name}: {k} {machine.get(k)!r}, {first[0]} has {first[1].get(k)!r}")
    if commit != first[2]:
        problems.append(f"{name}: harness commit {commit}, {first[0]} has {first[2]}")

# Every VM builds the same images: their versions must agree.
images = {}
for vm in vms:
    for path in glob.glob(f"{vm}/images/*.json"):
        img, key = load(path), os.path.basename(path)
        if key in images and images[key]["versions"] != img["versions"]:
            problems.append(f"{os.path.basename(vm)}: image {key} has versions {img['versions']}, another VM {images[key]['versions']}")
        images.setdefault(key, img)

# Every VM ran its fixed-rate passes at the same rates: the campaign's rates.json.
rates = None
for vm in vms:
    if os.path.exists(f"{vm}/rates.json"):
        if rates is None:
            rates = load(f"{vm}/rates.json")
        elif load(f"{vm}/rates.json") != rates:
            problems.append(f"{os.path.basename(vm)}: its fixed rates differ from the other VMs'")

if problems:
    print("merge refused:\n  " + "\n  ".join(problems), file=sys.stderr)
    sys.exit(1)

for d in ("raw", "images", "parity"):
    shutil.rmtree(f"{OUT}/{d}", ignore_errors=True)
for rel, name in raw_files.items():
    os.makedirs(os.path.dirname(f"{OUT}/{rel}"), exist_ok=True)
    shutil.copy2(f"{OUT}/vms/{name}/{rel}", f"{OUT}/{rel}")
shutil.copytree(f"{vms[0]}/images", f"{OUT}/images")
shutil.copy2(f"{vms[0]}/machine.json", f"{OUT}/machine.json")
os.makedirs(f"{OUT}/parity")
for vm in vms:
    for path in glob.glob(f"{vm}/parity/*.json"):
        target = f"{OUT}/parity/{os.path.basename(path)}"
        # A subject passes parity if it passed on every VM: keep the first failure, else the first record.
        if not os.path.exists(target) or (load(target)["ok"] and not load(path)["ok"]):
            shutil.copy2(path, target)
with open(f"{OUT}/passes.csv", "w", newline="") as f:
    w = None
    for vm in vms:
        if not os.path.exists(f"{vm}/passes.csv"):
            continue
        for row in csv.DictReader(open(f"{vm}/passes.csv")):
            if w is None:
                w = csv.DictWriter(f, ["vm", *row])
                w.writeheader()
            w.writerow({"vm": os.path.basename(vm), **row})
if rates is not None:
    with open(f"{OUT}/rates.json", "w") as f:
        json.dump(rates, f, indent=1)
with open(f"{OUT}/vms.json", "w") as f:
    json.dump(records, f, indent=1)
print(f"merged {len(vms)} VMs, {len(raw_files)} raw files -> {OUT}", file=sys.stderr)
