#!/usr/bin/env python3
import os
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parent.parent
binary = root / "build/floworkos-kernel-release"
if not binary.is_file():
    raise SystemExit("Run scripts/build-initramfs.sh before testing kernel release.")

env = os.environ.copy()
env.pop("FLOW_CONFINE_ABS", None)


def run(*args: str, test_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(binary), *args],
        capture_output=True,
        text=True,
        env=env if test_env is None else test_env,
        check=False,
    )


expected = Path("/proc/sys/kernel/osrelease").read_text(encoding="utf-8").strip()
valid = run("-r")
if valid.returncode != 0 or valid.stdout != f"Running Linux {expected}\n" or valid.stderr:
    raise SystemExit(
        f"Unexpected FlowCode kernel-release result: "
        f"status={valid.returncode} stdout={valid.stdout!r} stderr={valid.stderr!r}"
    )

invalid_count = 0
for invalid_args in ((), ("-v",), ("-r", "extra")):
    invalid = run(*invalid_args)
    if invalid.returncode != 1 or "usage:" not in invalid.stderr:
        raise SystemExit(
            f"FlowCode kernel-release accepted invalid args {invalid_args!r}: "
            f"status={invalid.returncode} stderr={invalid.stderr!r}"
        )
    invalid_count += 1

denied_env = env.copy()
denied_env["FLOW_CONFINE_ABS"] = "1"
denied = run("-r", test_env=denied_env)
if denied.returncode != 1 or "cannot read kernel release" not in denied.stderr:
    raise SystemExit(
        f"FlowCode kernel-release hid a denied read: "
        f"status={denied.returncode} stderr={denied.stderr!r}"
    )

print(f"FlowCode kernel release: positive=1/1 negative={invalid_count + 1}/4")
