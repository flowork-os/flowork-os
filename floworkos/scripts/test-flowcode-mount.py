#!/usr/bin/env python3
import os
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parent.parent
flowc = root / "build/flowcode-bin/flowc"
source = root / "examples/mount.flow"
binary = root / "build/floworkos-mount"
rootfs_mount_link = root / "build/rootfs/bin/mount"

if not flowc.is_file() or not source.is_file() or not binary.is_file():
    raise SystemExit("Run scripts/build-rootfs.sh before testing FlowCode mount.")
if rootfs_mount_link.is_symlink():
    raise SystemExit("The rootfs must not expose BusyBox through /bin/mount.")

env = os.environ.copy()
env.pop("FLOW_CONFINE_ABS", None)


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(binary), *args],
        capture_output=True,
        text=True,
        env=env,
        check=False,
        timeout=10,
    )


for invalid_args in ((), ("unsupported",), ("proc", "extra")):
    invalid = run(*invalid_args)
    if invalid.returncode != 2 or "usage: floworkos-mount" not in invalid.stderr:
        raise SystemExit(
            f"FlowCode mount accepted invalid arguments {invalid_args!r}: "
            f"status={invalid.returncode} stderr={invalid.stderr!r}"
        )
    if invalid.stdout:
        raise SystemExit("Invalid FlowCode mount arguments wrote to stdout.")

print("FlowCode mount utility: invalid argument checks passed (3/3).")
