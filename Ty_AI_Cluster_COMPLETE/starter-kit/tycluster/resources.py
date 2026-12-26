r"""Resource ceilings and growth: a configurable ceiling, separate from real hardware.

This follows how Ty's "OpenClaw & Omega Viewer" and "Project Alpha and Omega"
already work through their shared policy
(F:\ExecutionKiosk\Integrations\AdaptiveResources\policy.json, read-only here):

  * a configurable RAM ceiling (saved there as memory_limit_mib = 637,050,000,000,
    about 667,995 TB in decimal units), with automatic workload sizing on;
  * the ceiling is kept apart from actual RAM and from model budgets;
  * the real allowance is the smallest of the ceiling, measured available memory
    minus a reserve, and the model's own limits (e.g. Qwen's 32,768-token context).

A high ceiling lets the system grow onto bigger hardware or more endpoints with no
code change, but configured RAM ceilings do not create physical RAM. This module
never allocates memory to match a ceiling; it only reads numbers.

All sizes are integer MiB. Python ints have no fixed size, so ceilings of 666 TB
and far beyond are stored and compared exactly.
"""
from __future__ import annotations

import ctypes
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from .schema import atomic_write_json, read_json, utc_now

MIB = 1024 * 1024
TB_IN_MIB = 1_000_000_000_000 // MIB  # decimal TB -> MiB (about 953,674)

DEFAULT_POLICY = {
    "version": 1,
    # Same value as Ty's saved shared policy (about 666 TB and more).
    "ram_ceiling_mib": 637_050_000_000,
    "vram_ceiling_mib": 637_050_000_000,
    "disk_ceiling_mib": 637_050_000_000,
    "max_workers_ceiling": 1024,
    "auto_sizing": True,
    # Safety settings
    "reserve_mib": 8192,            # preferred RAM kept free (same as the saved shared policy)
    "min_reserve_mib": 1024,        # on small machines the reserve shrinks to this, never below
    "reserve_fraction": 0.25,       # ...and never more than this share of total RAM
    "vram_reserve_mib": 1024,
    "disk_reserve_mib": 1024,       # existing apps keep a 1 GiB disk reserve
    "cpu_threads_ceiling": 4,       # same as the saved shared policy
    # Slow-PC defaults
    "slow_pc_max_workers": 2,       # at most 2 local workers while RAM budget < grow_above
    "grow_above_ram_mib": 65_536,   # above 64 GiB effective RAM, more workers are allowed
    "manual_workers": 1,            # used when auto_sizing is off (Slow mode)
    # Per-worker estimates and model limits
    "per_worker_ram_mib": 4096,     # rough RAM for one extra local model worker
    "per_worker_vram_mib": 3072,    # rough VRAM for one extra GPU model worker
    "model_ram_limit_mib": None,    # optional model limit; None = no model RAM limit known
    "model_context_tokens": 32768,  # Qwen3-4B loaded context on tysbox
    "max_context_tokens": 32768,
    "max_batch_size": 64,
}


class PolicyError(ValueError):
    pass


def policy_path(home) -> Path:
    return Path(home) / "resource_policy.json"


def load_policy(home) -> dict:
    """Read the policy, filling missing keys with defaults. Creates it if absent."""
    path = policy_path(home)
    data = dict(DEFAULT_POLICY)
    if path.exists():
        try:
            saved = read_json(path)
        except (OSError, ValueError) as exc:
            raise PolicyError(f"resource_policy.json is unreadable: {exc}") from exc
        if not isinstance(saved, dict):
            raise PolicyError("resource_policy.json must be a JSON object")
        data.update(saved)
    else:
        atomic_write_json(path, data)
    validate_policy(data)
    return data


def validate_policy(p: dict) -> None:
    for key in ("ram_ceiling_mib", "vram_ceiling_mib", "disk_ceiling_mib", "max_workers_ceiling"):
        v = p.get(key)
        if type(v) is not int or v < 0:  # bool is a subclass of int; reject it
            raise PolicyError(f"{key} must be a whole number >= 0 (huge values are allowed)")
    if type(p.get("auto_sizing")) is not bool:
        raise PolicyError("auto_sizing must be true or false")


# ---------------------------------------------------------------- measuring
def _windows_memory() -> tuple[int, int]:
    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    m = MEMORYSTATUSEX()
    m.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
        raise OSError("GlobalMemoryStatusEx failed")
    return m.ullTotalPhys // MIB, m.ullAvailPhys // MIB


def _linux_memory() -> tuple[int, int]:
    fields = {}
    for line in Path("/proc/meminfo").read_text(encoding="ascii").splitlines():
        k, v = line.split(":", 1)
        fields[k] = int(v.split()[0])
    return fields["MemTotal"] // 1024, fields.get("MemAvailable", fields["MemFree"]) // 1024


def measure_memory() -> dict:
    try:
        if sys.platform == "win32":
            total, avail = _windows_memory()
            src = "windows_GlobalMemoryStatusEx"
        else:
            total, avail = _linux_memory()
            src = "linux_proc_meminfo"
        return {"ram_total_mib": total, "ram_available_mib": avail, "ram_source": src}
    except Exception as exc:  # safe fallback: unknown, treated conservatively
        return {"ram_total_mib": None, "ram_available_mib": None,
                "ram_source": f"unavailable ({type(exc).__name__})"}


def measure_vram(run=None) -> dict:
    """Read NVIDIA VRAM with nvidia-smi if it exists; otherwise report unknown.

    Tests may pass a runner that returns fake nvidia-smi stdout. The default
    runner calls the real tool. This function does not invent VRAM numbers.
    A tysbox GPU read still waits for Ty.
    """
    runner = subprocess.run if run is None else run
    try:
        out = runner(["nvidia-smi", "--query-gpu=memory.total,memory.used",
                      "--format=csv,noheader,nounits"],
                     capture_output=True, text=True, timeout=10)
        if out.returncode == 0 and out.stdout.strip():
            total, used = [int(float(x)) for x in out.stdout.strip().splitlines()[0].split(",")[:2]]
            return {"vram_total_mib": total, "vram_free_mib": max(0, total - used), "vram_source": "nvidia-smi"}
    except Exception:
        pass
    return {"vram_total_mib": None, "vram_free_mib": None, "vram_source": "not detected"}


def measure_disk(path) -> dict:
    try:
        u = shutil.disk_usage(str(path))
        return {"disk_total_mib": u.total // MIB, "disk_free_mib": u.free // MIB}
    except Exception:
        return {"disk_total_mib": None, "disk_free_mib": None}


def measure(home) -> dict:
    m = {"measured_at": utc_now()}
    m.update(measure_memory())
    m.update(measure_vram())
    m.update(measure_disk(home))
    m["cpu_threads"] = os.cpu_count() or 1
    return m


# ---------------------------------------------------------------- planning
def _min_known(*values):
    known = [v for v in values if v is not None]
    return min(known) if known else 0


def plan(policy: dict, measured: dict, registered_workers: int | None = None) -> dict:
    """Compute effective budgets and sizing. Pure arithmetic; allocates nothing."""
    validate_policy(policy)
    preferred = int(policy.get("reserve_mib", 8192))
    reserve = preferred
    total = measured.get("ram_total_mib")
    if total:
        # Adaptive reserve: never hold back more than reserve_fraction of total RAM,
        # and never less than min_reserve_mib. Big PCs keep the full 8 GiB reserve.
        reserve = min(preferred, max(int(policy.get("min_reserve_mib", 1024)),
                                    int(total * float(policy.get("reserve_fraction", 0.25)))))

    # RAM: effective = min(ceiling, measured available - reserve, model limit)
    avail = measured.get("ram_available_mib")
    ram_after_reserve = None if avail is None else max(0, avail - reserve)
    ram_effective = _min_known(policy["ram_ceiling_mib"], ram_after_reserve,
                               policy.get("model_ram_limit_mib"))
    ram_effective = max(0, ram_effective)

    # VRAM (optional)
    vfree = measured.get("vram_free_mib")
    vram_after_reserve = None if vfree is None else max(0, vfree - int(policy.get("vram_reserve_mib", 1024)))
    vram_effective = None if vfree is None else min(policy["vram_ceiling_mib"], vram_after_reserve)

    # Disk on the data drive
    dfree = measured.get("disk_free_mib")
    disk_after_reserve = None if dfree is None else max(0, dfree - int(policy.get("disk_reserve_mib", 1024)))
    disk_effective = 0 if dfree is None else min(policy["disk_ceiling_mib"], disk_after_reserve)

    cpu = int(measured.get("cpu_threads") or 1)
    threads = max(1, min(int(policy.get("cpu_threads_ceiling", 4)), cpu))

    reasons = []
    per_ram = max(1, int(policy.get("per_worker_ram_mib", 4096)))
    if not policy["auto_sizing"]:
        workers = max(1, int(policy.get("manual_workers", 1)))
        reasons.append("auto_sizing off: using manual_workers")
    else:
        by_ram = ram_effective // per_ram
        workers = max(1, by_ram)
        if by_ram == 0:
            constrained = True
            reasons.append("effective RAM is below one worker's estimate: Slow mode, 1 worker")
        reasons.append(f"RAM allows {by_ram} worker(s) at {per_ram} MiB each")
        if ram_effective < int(policy.get("grow_above_ram_mib", 65536)):
            cap = int(policy.get("slow_pc_max_workers", 2))
            if workers > cap:
                reasons.append(f"effective RAM below {policy.get('grow_above_ram_mib', 65536)} MiB: capped at {cap}")
            workers = min(workers, cap)
        if vram_effective is not None and vram_effective > 0:
            by_vram = max(1, vram_effective // max(1, int(policy.get("per_worker_vram_mib", 3072))))
            # VRAM limits only GPU workers; keep at least the RAM-based count if models run on CPU.
            reasons.append(f"free VRAM allows about {by_vram} GPU worker(s)")
    if workers > policy["max_workers_ceiling"]:
        reasons.append(f"capped by max_workers_ceiling {policy['max_workers_ceiling']}")
    workers = min(workers, policy["max_workers_ceiling"])
    if registered_workers is not None and registered_workers > 0 and workers > registered_workers:
        reasons.append(f"only {registered_workers} enabled worker(s) registered")
        workers = registered_workers
    workers = max(0, workers)

    # Context and batch sizes grow with the effective RAM budget, within model limits.
    model_ctx = int(policy.get("model_context_tokens", 32768))
    ctx_cap = min(model_ctx, int(policy.get("max_context_tokens", 32768)))
    if ram_effective >= 65536:
        context = ctx_cap
    elif ram_effective >= 16384:
        context = min(ctx_cap, 16384)
    elif ram_effective >= 4096:
        context = min(ctx_cap, 8192)
    else:
        context = min(ctx_cap, 4096)
    if ram_effective >= 65536:
        batch = int(policy.get("max_batch_size", 64))
    elif ram_effective >= 16384:
        batch = 32
    elif ram_effective >= 4096:
        batch = 16
    else:
        batch = 8

    deferred = False
    constrained = locals().get("constrained", False)
    if reserve != preferred:
        reasons.append(f"reserve reduced from {preferred} to {reserve} MiB for this machine's size")
    if avail is None:
        constrained = True
        workers = min(workers, 1)
        reasons.append("RAM measurement unavailable: staying at 1 worker")
    if dfree is not None and disk_effective <= 0:
        deferred = True
        workers = 0
        reasons.append("disk reserve reached: new work deferred")
    if avail is not None and ram_after_reserve is not None and ram_after_reserve <= 0:
        # Not enough RAM for even one estimated worker: keep going one at a time
        # (Slow mode) if anything is left above the minimum reserve, else defer.
        if avail > int(policy.get("min_reserve_mib", 1024)):
            constrained = True
            workers = min(workers, 1)
            reasons.append("low memory: Slow mode, 1 worker at a time")
        else:
            deferred = True
            workers = 0
            reasons.append("RAM reserve reached: new work deferred")

    return {
        "ceiling": {
            "ram_ceiling_mib": policy["ram_ceiling_mib"],
            "vram_ceiling_mib": policy["vram_ceiling_mib"],
            "disk_ceiling_mib": policy["disk_ceiling_mib"],
            "max_workers_ceiling": policy["max_workers_ceiling"],
        },
        "measured": {k: measured.get(k) for k in (
            "ram_total_mib", "ram_available_mib", "ram_source", "vram_total_mib", "vram_free_mib",
            "vram_source", "disk_total_mib", "disk_free_mib", "cpu_threads")},
        "effective": {
            "ram_budget_mib": ram_effective,
            "vram_budget_mib": vram_effective,
            "disk_budget_mib": disk_effective,
            "workers": workers,
            "cpu_threads": threads,
            "context_tokens": context,
            "batch_size": batch,
            "deferred": deferred,
            "constrained": constrained,
        },
        "auto_sizing": policy["auto_sizing"],
        "reserve_mib": reserve,
        "preferred_reserve_mib": preferred,
        "reasons": reasons,
        "note": "Configured RAM ceilings do not create physical RAM. Nothing is allocated to match a ceiling.",
    }


def current_plan(home, registered_workers: int | None = None, measured: dict | None = None) -> dict:
    policy = load_policy(home)
    return plan(policy, measured if measured is not None else measure(home), registered_workers)


def fmt_mib(v) -> str:
    if v is None:
        return "unknown"
    tb = v * MIB / 1_000_000_000_000
    if tb >= 1:
        return f"{v:,} MiB (~{tb:,.1f} TB)"
    return f"{v:,} MiB (~{v / 1024:,.1f} GiB)"


def format_plan(p: dict) -> str:
    c, m, e = p["ceiling"], p["measured"], p["effective"]
    lines = [
        "RESOURCE PLAN (ceiling, measured and effective are kept separate)",
        f"  auto_sizing: {p['auto_sizing']}   RAM reserve: {fmt_mib(p['reserve_mib'])}",
        "  CEILING (configured upper limits):",
        f"    RAM   {fmt_mib(c['ram_ceiling_mib'])}",
        f"    VRAM  {fmt_mib(c['vram_ceiling_mib'])}",
        f"    disk  {fmt_mib(c['disk_ceiling_mib'])}",
        f"    max workers {c['max_workers_ceiling']}",
        "  MEASURED (real hardware right now):",
        f"    RAM   total {fmt_mib(m['ram_total_mib'])}, available {fmt_mib(m['ram_available_mib'])} [{m['ram_source']}]",
        f"    VRAM  total {fmt_mib(m['vram_total_mib'])}, free {fmt_mib(m['vram_free_mib'])} [{m['vram_source']}]",
        f"    disk  free {fmt_mib(m['disk_free_mib'])} of {fmt_mib(m['disk_total_mib'])}",
        f"    CPU threads {m['cpu_threads']}",
        "  EFFECTIVE (what the cluster will actually use = smallest of the limits):",
        f"    RAM budget {fmt_mib(e['ram_budget_mib'])}",
        f"    VRAM budget {fmt_mib(e['vram_budget_mib'])}",
        f"    disk budget {fmt_mib(e['disk_budget_mib'])}",
        f"    workers at once {e['workers']}   CPU threads {e['cpu_threads']}   "
        f"context {e['context_tokens']} tokens   batch {e['batch_size']}",
        f"    deferred: {e['deferred']}   constrained (Slow mode): {e['constrained']}",
    ]
    lines += [f"    - {r}" for r in p["reasons"]]
    lines.append("  " + p["note"])
    return "\n".join(lines)


def compact(p: dict) -> dict:
    """Small summary stored in unit checkpoints and the event log."""
    return {
        "ceiling_ram_mib": p["ceiling"]["ram_ceiling_mib"],
        "measured_ram_available_mib": p["measured"]["ram_available_mib"],
        "measured_vram_free_mib": p["measured"]["vram_free_mib"],
        "measured_disk_free_mib": p["measured"]["disk_free_mib"],
        "effective_ram_budget_mib": p["effective"]["ram_budget_mib"],
        "effective_workers": p["effective"]["workers"],
        "deferred": p["effective"]["deferred"],
        "context_tokens": p["effective"]["context_tokens"],
        "batch_size": p["effective"]["batch_size"],
    }
