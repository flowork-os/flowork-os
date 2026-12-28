#!/usr/bin/env python3
import os
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parent.parent
flowc = root / "build/flowcode-bin/flowc"
source = root / "examples/sync-filesystem.flow"

if not flowc.is_file() or not source.is_file():
    raise SystemExit("Build the FlowCode toolchain before testing filesystem sync.")

base_env = os.environ.copy()
base_env.pop("FLOW_CONFINE_ABS", None)

with tempfile.TemporaryDirectory(prefix="floworkos-sync-") as tmp:
    binary = Path(tmp) / "floworkos-sync"
    subprocess.run(
        [str(flowc), "build", str(source), "-o", str(binary), "--native"],
        check=True,
        timeout=300,
    )

    success = subprocess.run(
        [str(binary)],
        capture_output=True,
        text=True,
        env=base_env,
        check=False,
        timeout=60,
    )
    if success.returncode != 0 or success.stdout or success.stderr:
        raise SystemExit(
            f"Filesystem sync failed: rc={success.returncode}, "
            f"stdout={success.stdout!r}, stderr={success.stderr!r}"
        )

    invalid_args = subprocess.run(
        [str(binary), "unexpected"],
        capture_output=True,
        text=True,
        env=base_env,
        check=False,
        timeout=60,
    )
    if invalid_args.returncode != 2 or "usage: floworkos-sync" not in invalid_args.stderr:
        raise SystemExit(
            f"Invalid arguments were not rejected: rc={invalid_args.returncode}, "
            f"stderr={invalid_args.stderr!r}"
        )

    confined_env = base_env.copy()
    confined_env["FLOW_CONFINE_ABS"] = "1"
    confined = subprocess.run(
        [str(binary)],
        capture_output=True,
        text=True,
        env=confined_env,
        check=False,
        timeout=60,
    )
    if (
        confined.returncode != 1
        or "floworkos-sync: failed to sync root filesystem" not in confined.stderr
    ):
        raise SystemExit(
            f"Filesystem sync confinement failure was not reported: "
            f"rc={confined.returncode}, stderr={confined.stderr!r}"
        )

print("FlowCode filesystem sync utility tests passed (success, arguments, confinement).")
