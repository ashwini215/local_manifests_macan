#!/usr/bin/env python3
"""Apply WildKernels v2.4.0-r3 features that match the 6.12.81 GKI tree."""

from pathlib import Path
import subprocess

from paths import ROOT

KERNEL = ROOT / "kernel/platform/kernel-6.12/common"
PATCHES = ROOT / "sources/kernel_patches"

APPLY = [
    "oneplus/module_overlay/0001-module-Add-module-intercept-and-overlay-mechanism-android16-6.12.patch",
    "oneplus/0001-misc-oplus-sdp-900ma.patch",
    "common/optimized_mem_operations.patch",
    "common/file_struct_8bytes_align.patch",
    "common/reduce_cache_pressure.patch",
    "common/mem_opt_prefetch.patch",
    "common/optimise_memcmp.patch",
    "common/minimise_wakeup_time.patch",
    "common/int_sqrt.patch",
    "common/reduce_gc_thread_sleep_time.patch",
    "common/add_timeout_wakelocks_globally.patch",
    "common/f2fs_reduce_congestion.patch",
    "common/reduce_freeze_timeout.patch",
    "common/add_limitation_scaling_min_freq.patch",
    "common/re_write_limitation_scaling_min_freq.patch",
    "common/adjust_cpu_scan_order.patch",
    "common/avoid_extra_s2idle_wake_attempts.patch",
    "common/disable_cache_hot_buddy.patch",
    "common/f2fs_enlarge_min_fsync_blocks.patch",
    "common/increase_ext4_default_commit_age.patch",
    "common/increase_sk_mem_packets.patch",
    "common/reduce_pci_pme_wakeups.patch",
    "common/silence_irq_cpu_logspam.patch",
    "common/silence_system_logspam.patch",
    "common/fair_6.12_d40d3f77.patch",
    "common/cpufreq_force_schedutil_6.12.patch",
    "common/rcu_unbound_6.12.patch",
    "common/kernfs_stackbuf_6.12.patch",
    "common/droidspaces/fix_sysvipc_kabi_a16-6.12.patch",
    "common/droidspaces/fix_anon_dev_order_6.12.patch",
    "common/droidspaces/0001-Return-ghost-task-if-task-is-null-and-is-requested-b.patch",
    "common/adios/adios_ioscheduler_6.12.patch",
    "common/ntsync/ntsync_compat_android16-6.12.patch",
    "common/unicode_bypass_fix_6.1+.patch",
    "common/hide_adb_jdwp_sockets.patch",
    "common/hide_adb_jdwp_sockets.patch",
]

def run_patch(name: str) -> None:
    path = PATCHES / name
    cmd = ["patch", "--batch", "--forward", "--no-backup-if-mismatch", "-p1"]
    dry = subprocess.run(cmd[:2] + ["--dry-run"] + cmd[2:], cwd=KERNEL,
                         input=path.read_bytes(), stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT)
    if dry.returncode:
        raise SystemExit(f"Patch no longer matches: {name}\n{dry.stdout.decode(errors='replace')}")
    applied = subprocess.run(cmd, cwd=KERNEL, input=path.read_bytes(),
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if applied.returncode:
        raise SystemExit(f"Patch failed after dry-run: {name}\n{applied.stdout.decode(errors='replace')}")
    print(f"APPLIED {name}")

for patch_name in APPLY:
    run_patch(patch_name)

# Wild's android16-6.12 flow replaces the upstream ntsync implementation,
# which is present in GKI but marked BROKEN, with its Android 16 compat copy.
for relative in ("drivers/misc/ntsync.c", "include/uapi/linux/ntsync.h"):
    path = KERNEL / relative
    if not path.is_file():
        raise SystemExit(f"Expected upstream NTSync file is missing: {relative}")
    path.unlink()
print("REMOVED upstream NTSync files as in Wild's android16-6.12 flow")
run_patch("common/ntsync/ntsync_base.patch")

LOCAL_PATCH = Path(__file__).resolve().parents[1] / "patches/0002-fix-adb-jdwp-susfs-placement.patch"
local_cmd = ["patch", "--batch", "--forward", "--no-backup-if-mismatch", "-p1"]
local_dry = subprocess.run(
    local_cmd[:2] + ["--dry-run"] + local_cmd[2:],
    cwd=KERNEL,
    input=LOCAL_PATCH.read_bytes(),
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
)
if local_dry.returncode:
    raise SystemExit(
        f"JDWP/SUSFS placement fix no longer matches:\n"
        f"{local_dry.stdout.decode(errors='replace')}"
    )
local_done = subprocess.run(local_cmd, cwd=KERNEL, input=LOCAL_PATCH.read_bytes(),
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
if local_done.returncode:
    raise SystemExit(
        f"JDWP/SUSFS placement fix failed after dry-run:\n"
        f"{local_done.stdout.decode(errors='replace')}"
    )
print("APPLIED local JDWP/SUSFS placement fix")
