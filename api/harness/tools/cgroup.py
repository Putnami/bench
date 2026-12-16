"""A container's CPU and memory counters, from cgroup v2 or cgroup v1.

The reference machine runs cgroup v2: one directory per container, with cpu.stat (usage_usec),
memory.current and memory.peak. Some development machines still run cgroup v1: one directory per
controller, cpuacct.usage (nanoseconds), memory.usage_in_bytes and memory.max_usage_in_bytes. The
host's tree is mounted at /host/cgroup; the caller's own is /sys/fs/cgroup.
"""
import glob
import os

HOST = "/host/cgroup"


class Cgroup:
    def __init__(self, cpu, memory, v1):
        self.cpu, self.memory, self.v1 = cpu, memory, v1

    def usage_usec(self):
        if self.v1:
            return _read_int(os.path.join(self.cpu, "cpuacct.usage")) // 1000
        with open(os.path.join(self.cpu, "cpu.stat")) as f:
            for line in f:
                key, value = line.split()
                if key == "usage_usec":
                    return int(value)
        raise RuntimeError(f"no usage_usec in {self.cpu}")

    def memory_current(self):
        return _read_int(os.path.join(self.memory, "memory.usage_in_bytes" if self.v1 else "memory.current"))

    def peak_file(self):
        """The resettable peak memory file: (path, label)."""
        if self.v1:
            return os.path.join(self.memory, "memory.max_usage_in_bytes"), "memory.max_usage_in_bytes reset"
        return os.path.join(self.memory, "memory.peak"), "memory.peak reset"


def _read_int(path):
    with open(path) as f:
        return int(f.read().split()[0])


def _is_v1(root):
    return os.path.isdir(os.path.join(root, "cpuacct")) and not os.path.exists(os.path.join(root, "cgroup.controllers"))


def _find(root, container_id):
    for path in (f"{root}/system.slice/docker-{container_id}.scope", f"{root}/docker/{container_id}"):
        if os.path.isdir(path):
            return path
    dirs = [p for p in glob.glob(f"{root}/**/*{container_id}*", recursive=True) if os.path.isdir(p)]
    return min(dirs, key=len) if dirs else None


def of_container(container_id, root=HOST):
    """The cgroup of a container, or None when it has none (yet)."""
    if _is_v1(root):
        cpu, memory = _find(f"{root}/cpuacct", container_id), _find(f"{root}/memory", container_id)
        return Cgroup(cpu, memory, True) if cpu and memory else None
    path = _find(root, container_id)
    return Cgroup(path, path, False) if path else None


def own():
    """The caller's own cgroup (a container sees its own at /sys/fs/cgroup)."""
    root = "/sys/fs/cgroup"
    if _is_v1(root):
        return Cgroup(f"{root}/cpuacct", f"{root}/memory", True)
    return Cgroup(root, root, False)
