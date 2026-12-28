#!/usr/bin/env python3
import os
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parent.parent
binary = root / "build/floworkos-mkdir"
if not binary.is_file():
    raise SystemExit("Run scripts/build-rootfs.sh before testing FlowCode mkdir.")

env = os.environ.copy()
env.pop("FLOW_CONFINE_ABS", None)


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(binary), *args],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


with tempfile.TemporaryDirectory(prefix="floworkos-mkdir-") as temporary:
    base = Path(temporary)
    target = base / "nested" / "runtime"

    created = run("-p", str(target))
    if created.returncode != 0 or not target.is_dir():
        raise SystemExit(
            f"FlowCode mkdir failed to create nested path: "
            f"status={created.returncode} stderr={created.stderr!r}"
        )
    if created.stdout or created.stderr:
        raise SystemExit("Successful FlowCode mkdir must not emit output.")

    repeated = run("-p", str(target))
    if repeated.returncode != 0 or not target.is_dir():
        raise SystemExit(
            f"FlowCode mkdir was not idempotent: "
            f"status={repeated.returncode} stderr={repeated.stderr!r}"
        )

    blocker = base / "regular-file"
    blocker.write_text("not a directory", encoding="utf-8")
    failed = run("-p", str(blocker / "child"))
    if failed.returncode == 0 or "floworkos-mkdir:" not in failed.stderr:
        raise SystemExit(
            f"FlowCode mkdir did not report a filesystem error: "
            f"status={failed.returncode} stderr={failed.stderr!r}"
        )
    if (blocker / "child").exists():
        raise SystemExit("FlowCode mkdir created a child beneath a regular file.")

    for invalid_args in ((), ("-m", str(base / "unsupported")), ("-p", "")):
        invalid = run(*invalid_args)
        if invalid.returncode != 1 or not invalid.stderr:
            raise SystemExit(
                f"FlowCode mkdir accepted invalid arguments {invalid_args!r}: "
                f"status={invalid.returncode} stderr={invalid.stderr!r}"
            )

print("FlowCode mkdir: positive=2/2 negative=4/4")
